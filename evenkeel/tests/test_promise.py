import json
import shutil
import subprocess
from pathlib import Path

import pytest

from evenkeel.promise import check

HERE = Path(__file__).parent.parent / "demo" / "promise"


@pytest.mark.skipif(not shutil.which("node"), reason="needs node")
def test_page_engine_and_python_checker_agree():
    r = subprocess.run(["node", str(HERE / "test.js")], capture_output=True, text=True); assert r.returncode == 0, r.stdout[-2000:] + r.stderr


@pytest.mark.skipif(not shutil.which("node"), reason="needs node")
def test_forged_certificates_are_refused():
    make = "const E=require('./engine.js');const d={title:'t',unit:'u',kind:'cut',ceil:.05,err:0,items:[...Array(30)].map((_,i)=>({name:'n'+i,base:100+i,rep:90+i}))};const P=E.plan(d,.5);console.log(JSON.stringify(E.certificate(d,P,'5',d.items.map(x=>x.rep))))"
    good = json.loads(subprocess.run(["node", "-e", make], cwd=HERE, capture_output=True, text=True, check=True).stdout)
    floor, drawn, bad = check(good); assert not bad and drawn and floor == pytest.approx(150)
    first = next(iter(good["found"]))
    for forged in (good | {"floor": good["floor"] * 1.01}, good | {"seed": "6"}, good | {"plan": good["plan"].replace("ceiling 0.05", "ceiling 0.04")},
                   good | {"found": {k: v for k, v in good["found"].items() if k != first}}, good | {"found": good["found"] | {first: 1}}):
        assert check(forged)[0] is None
