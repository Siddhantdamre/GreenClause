"""Talk to a real building system over BACnet/IP (the common building-control protocol).

Safety design: Evenkeel never erases what the building wants to do. It writes at its own
low priority, and lets go by writing "null", which hands the point straight back to the
building's own program. Operators and safety systems use stronger priorities and always win.
"""
from __future__ import annotations

from bacpypes3.apdu import ErrorRejectAbortNack
from bacpypes3.app import Application
from bacpypes3.argparse import SimpleArgumentParser
from bacpypes3.pdu import Address
from bacpypes3.primitivedata import Null, ObjectIdentifier

PRIORITY = 14      # 16 is weakest; 8 is a person's manual override; 1 to 5 are life safety and equipment protection


class BacnetPort:
    """points: {name: (address, 'analog-value,1')}. Only listed points can ever be written."""
    def __init__(self, app, points: dict, writable: set[str]):
        self.app, self.points, self.writable, self.held = app, points, set(writable), set()

    @classmethod
    def open(cls, local: str, points: dict, writable: set[str], name="evenkeel", instance=599001):
        args = SimpleArgumentParser().parse_args(["--address", local, "--name", name, "--instance", str(instance)])
        return cls(Application.from_args(args), points, writable)

    async def read(self, name: str) -> float:
        a, o = self.points[name]
        v = await self.app.read_property(Address(a), ObjectIdentifier(o), "present-value")
        if isinstance(v, ErrorRejectAbortNack): raise IOError(f"{name}: {v}")
        return float(v)

    async def _write(self, name, value):
        if name not in self.writable: raise PermissionError(f"{name} is not on the list of points Evenkeel may write")
        a, o = self.points[name]
        r = await self.app.write_property(Address(a), ObjectIdentifier(o), "present-value", value, None, PRIORITY)
        if isinstance(r, ErrorRejectAbortNack): raise IOError(f"{name}: {r}")

    async def release(self, name: str):
        await self._write(name, Null(())); self.held.discard(name)

    async def release_all(self):
        """Hand every point back. Tries them all even if one fails."""
        bad = []
        for n in list(self.held):
            try: await self.release(n)
            except Exception as e: bad.append(f"{n}: {e}")
        if bad: raise IOError("could not release " + "; ".join(bad))

    async def hold(self, name: str, change) -> tuple[float, float]:
        """Let go, read what the building wants now, then write the adjusted value. Returns (wanted, written)."""
        await self.release(name)
        base = await self.read(name); new = change(base)
        if new != base:
            await self._write(name, float(new)); self.held.add(name)
        return base, new

    def close(self): self.app.close()
