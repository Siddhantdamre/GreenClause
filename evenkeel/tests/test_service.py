import asyncio, csv, json, math, random
import pytest
from evenkeel.__main__ import main
from evenkeel.service import Site, apply_plan, read_csv

PTS = [dict(name="CLG", kind="zone_cooling_setpoint", serves="Office"), dict(name="SAT", kind="supply_air_temp", serves="AHU1"),
       dict(name="DHW", kind="hot_water_temp", serves="domestic hot water")]

def row(d, r, on=()):
    T = 12 + 12 * math.sin((d - 100) / 58) + r.gauss(0, 3); c = 1000 + 12 * max(12 - T, 0) + 15 * max(T - 15, 0) + r.gauss(0, 20) - 60 * len(on)
    return dict(cost=c, co2=c, discomfort=2.0 + r.gauss(0, .2), temp=T, weekday=d % 7, dew=5.0, sun=100.0)

def test_cli_end_to_end_and_restart(tmp_path, capsys):
    pts, st, h = tmp_path / "p.json", tmp_path / "s.json", tmp_path / "h.csv"; pts.write_text(json.dumps(PTS)); r = random.Random(1)
    H = [row(d, r) for d in range(365)]
    with open(h, "w", newline="") as f: w = csv.DictWriter(f, H[0]); w.writeheader(); w.writerows(H)
    main(["points", str(pts)]); assert "protected" in capsys.readouterr().out
    main(["start", str(st), str(pts), "--seed", "3", "--history", str(h)]); capsys.readouterr()
    site = Site(str(st))
    for d in range(91): site.finish_day(**row(d, r, site.plan()["change"]))
    again = Site(str(st)); assert again.plan() == site.plan() and again.pilot.statement() == site.pilot.statement()
    main(["statement", str(st)]); s = json.loads(capsys.readouterr().out); assert s["proven"] and s["ledger_ok"]

def test_edited_state_is_caught(tmp_path):
    st = tmp_path / "s.json"; site = Site.create(str(st), PTS, 3); r = random.Random(2)
    for d in range(92): site.finish_day(**row(d, r))
    good = st.read_text()
    for d in (0, 50, 91):
        x = json.loads(good); x["days"][d]["cost"] *= 0.5; st.write_text(json.dumps(x))
        with pytest.raises(ValueError, match="edited"): Site(str(st))
    st.write_text(good); Site(str(st))

def test_bad_readings_are_refused(tmp_path):
    site = Site.create(str(tmp_path / "s.json"), PTS, 3)
    with pytest.raises(ValueError, match="missing"): site.finish_day(cost=5, co2=1, weekday=0)
    with pytest.raises(ValueError, match="meter"): site.finish_day(cost=0, co2=1, weekday=0, temp=3)
    assert site.today == 0

def test_bacnet_against_a_real_protocol_stack(tmp_path):
    """Two BACnet/IP devices talk over this machine's network: one plays the building."""
    pytest.importorskip("bacpypes3")
    from bacpypes3.app import Application
    from bacpypes3.argparse import SimpleArgumentParser
    from bacpypes3.local.analog import AnalogValueObject
    from bacpypes3.local.cmd import Commandable
    from evenkeel.bacnet import BacnetPort
    class AV(Commandable, AnalogValueObject): pass
    async def go():
        b = Application.from_args(SimpleArgumentParser().parse_args(["--address", "127.0.0.1/24:47820", "--name", "bldg", "--instance", "1001"]))
        mk = lambda i, n, v: AV(objectIdentifier=("analog-value", i), objectName=n, presentValue=v, relinquishDefault=v, units="degreesCelsius", statusFlags=[0, 0, 0, 0], eventState="normal", outOfService=False, covIncrement=0.1)
        clg, sat, dhw = mk(1, "CLG", 24.0), mk(2, "SAT", 12.8), mk(3, "DHW", 60.0)
        for o in (clg, sat, dhw): b.add_object(o)
        A = "127.0.0.1:47820"; pts = {"CLG": (A, "analog-value,1"), "SAT": (A, "analog-value,2"), "DHW": (A, "analog-value,3")}
        site = Site.create(str(tmp_path / "s.json"), PTS, 3)
        port = BacnetPort.open("127.0.0.1/24:47821", pts, {p for k in site.knobs for p in k.points}); r = random.Random(1); seen = set()
        try:
            for d in range(8):
                on = {p for c in site.plan()["change"] for p in c["points"]}; await apply_plan(site, port); seen |= on
                cool = any(c["kind"] == "zone_cooling_setpoint" for c in site.plan()["change"])      # setback does nothing while occupied
                assert await port.read("CLG") == pytest.approx(25.5 if cool else 24.0)
                assert await port.read("SAT") == pytest.approx(15.8 if "SAT" in on else 12.8, abs=1e-4)
                site.finish_day(**row(d, r))
            assert seen == {"CLG", "SAT"}
            await apply_plan(site, port, occupied=False)
            if any(c["kind"] == "setback" for c in site.plan()["change"]): assert await port.read("CLG") == 28.0
            await port.hold("CLG", lambda v: v + 1); await port.hold("CLG", lambda v: v + 1); assert await port.read("CLG") == 25.0     # does not creep
            with pytest.raises(PermissionError): await port.hold("DHW", lambda v: v - 5)
            from bacpypes3.pdu import Address; from bacpypes3.primitivedata import ObjectIdentifier
            await port.app.write_property(Address(A), ObjectIdentifier("analog-value,1"), "present-value", 22.0, None, 8)
            assert await port.read("CLG") == 22.0                                                                    # a person's override wins
            await port.app.write_property(Address(A), ObjectIdentifier("analog-value,1"), "present-value", __import__("bacpypes3.primitivedata", fromlist=["Null"]).Null(()), None, 8)
            await port.release_all(); assert await port.read("CLG") == 24.0 and await port.read("DHW") == 60.0
        finally: port.close(); b.close()
    asyncio.run(asyncio.wait_for(go(), 60))
