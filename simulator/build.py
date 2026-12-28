"""Exportar la tabla JFLAP y los programas de clase para uso local con file://."""
import hashlib
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
xml = (ROOT / "model/mtu.jff").read_bytes().replace(b"\r\n", b"\n")
model = ET.fromstring(xml)
assert model.findtext("tapes") == "4"
states = {e.get("id"): e.get("name") for e in model.findall("automaton/state")}
assert len(states) == 20
assert [e.get("name") for e in model.findall("automaton/state[initial]")] == ["INIT"]
assert [e.get("name") for e in model.findall("automaton/state[final]")] == ["ACCEPT"]
table = []
for t in model.findall("automaton/transition"):
    row = [states[t.findtext(k)] for k in ["from", "to"]]
    for field in ("read", "write", "move"):
        cells = {e.get("tape"): e.text or "" for e in t.findall(field)}
        assert len(cells) == 4
        row.append([cells[str(i)] for i in range(1, 5)])
    table.append(row)
assert len(table) == 100
data = {"sha256": hashlib.sha256(xml).hexdigest(), "table": table}
for name in ("slide225", "recovery"):
    data[name] = json.loads((ROOT / f"examples/{name}.json").read_text(encoding="utf8"))
out = HERE / "model.js"
js = "// Generado por simulator/build.py\nconst MODEL = " + json.dumps(data) + ";\n"
if "--check" in sys.argv:
    if out.read_text(encoding="utf8") != js:
        sys.exit("La tabla ha cambiado. Regenera model.js.")
else:
    out.write_text(js, encoding="utf8", newline="\n")
print("mtu.jff", data["sha256"])
