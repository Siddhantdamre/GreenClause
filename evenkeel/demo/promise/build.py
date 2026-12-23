"""build.py OUT.html   put the engine and the data into template.html"""
import sys
from pathlib import Path
H = Path(__file__).parent; t = (H / "template.html").read_text()
Path(sys.argv[1]).write_text(t.replace("__ENGINE__", (H / "engine.js").read_text()).replace("__DATA__", (H / "data.json").read_text()))
