"""Genera la MTU fija de cuatro cintas. No lee máquinas, entregas ni código de terceros."""
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "model" / "mtu.jff"
ANY = "~"          # comodín de JFLAP, en escritura conserva el símbolo
BLANK = ""         # elemento XML vacío, blanco de JFLAP
DATA = "01X"
CODES = {"0": "0", "1": "1", "X": "X", "B": BLANK}
BITS = "01"

# Cada nombre de fase también es observable en el diagrama.
LAYOUT = {
    "INIT": (65, 70), "COPY": (215, 70), "HOME": (365, 70),
    "LOAD": (510, 70), "RESET_N": (750, 110), "RESET_A": (530, 260),
    "READY": (930, 110), "ACCEPT": (690, 260), "REJECT": (1110, 230),
    "MATCH": (930, 400), "SKIP": (1210, 400), "REWIND": (1210, 600),
    "NEXT": (1060, 600), "READ": (730, 400), "BACK": (550, 400),
    "WRITE": (370, 400), "MOVE": (180, 400), "UPDATE": (180, 250),
    "RETURN": (360, 250), "HEADER": (365, 160),
}


def generate():
    actions = []

    def add(src, dst, a=ANY, b=ANY, c=ANY, d=ANY, *, set2=ANY, set3=ANY,
            set4=ANY, move="SSSS"):
        reads = (a, b, c, d)
        writes = (ANY, set2, set3, set4)
        # La generación es determinista incluso contando los comodines.
        for oldsrc, _, oldreads, _, _ in actions:
            if oldsrc == src and all(x == y or ANY in (x, y)
                                     for x, y in zip(reads, oldreads)):
                raise ValueError((src, reads, oldreads))
        assert src in LAYOUT and dst in LAYOUT and len(move) == 4
        actions.append((src, dst, reads, writes, move))

    # Carga de la palabra en C2. La marca temporal m se borra antes del paso cero.
    add("INIT", "COPY", "i", BLANK, BLANK, BLANK, set2="m", move="RRSS")
    for ch in DATA:
        add("COPY", "COPY", ch, BLANK, set2=ch, move="RRSS")
        add("HOME", "HOME", b=ch, move="SLSS")
    add("COPY", "HOME", "p", BLANK, move="RLSS")
    add("HOME", "LOAD", b="m", set2=BLANK, move="SRSS")
    for bit in BITS:
        add("LOAD", "LOAD", bit, c=BLANK, set3=bit, move="RSRS")
    for flag, boundary in (("N", "READY"), ("A", "ACCEPT")):
        reset = "RESET_" + flag
        add("LOAD", reset, flag, c=BLANK, move="RSLS")
        for bit in BITS:
            add(reset, reset, c=bit, move="SSLS")
        add(reset, boundary, c=BLANK, move="SSRS")

    # Un único READY por paso. NEXT continúa la búsqueda tras una regla descartada.
    for phase in ("READY", "NEXT"):
        add(phase, "MATCH", "r", move="RSSS")
        add(phase, "REJECT", "e")
    for x in BITS:
        for y in BITS:
            if x == y:
                add("MATCH", "MATCH", x, c=y, move="RSRS")
            else:
                add("MATCH", "SKIP", x, c=y, move="RSLS")
    add("MATCH", "READ", "c", c=BLANK, move="RSLS")
    for code, symbol in CODES.items():
        for actual in CODES.values():
            add("READ", "BACK" if actual == symbol else "SKIP", code, actual, move="RSSS")
    for x in "01cXBLRS":
        add("SKIP", "SKIP", x, move="RSSS")
    for flag in "AN":
        add("SKIP", "REWIND", flag, move="RSSS")
    for bit in BITS:
        add("REWIND", "REWIND", c=bit, move="SSLS")
        add("BACK", "BACK", c=bit, move="SSLS")
    add("REWIND", "NEXT", c=BLANK, move="SSRS")
    add("BACK", "WRITE", c=BLANK, move="SSRS")

    # Escritura local en C2. Cada movimiento simulado genera una letra en C4.
    for code, symbol in CODES.items():
        for old in CODES.values():
            add("WRITE", "MOVE", code, old, set2=symbol, move="RSSS")
    for direction in "LRS":
        add("MOVE", "UPDATE", direction, d=BLANK, set4=direction, move="R"+direction+"SR")
    for new in BITS:
        for old in BITS:
            add("UPDATE", "UPDATE", new, c=old, set3=new, move="RSRS")
    add("UPDATE", "RESET_A", "A", c=BLANK, move="RSLS")
    add("UPDATE", "RETURN", "N", c=BLANK, move="LSLS")
    for x in "01rcXBLRSAN":
        add("RETURN", "RETURN", x, move="LSSS")
    add("RETURN", "HEADER", "p", move="RSSS")
    for bit in BITS:
        add("HEADER", "HEADER", bit, move="RSSS")
    add("HEADER", "RESET_N", "N", move="RSSS")
    return actions


def build(path=MODEL):
    root = ET.Element("structure")
    ET.SubElement(root, "type").text = "turing"
    ET.SubElement(root, "tapes").text = "4"
    aut = ET.SubElement(root, "automaton")
    ids = {name: str(i) for i, name in enumerate(LAYOUT)}
    for name, (x, y) in LAYOUT.items():
        s = ET.SubElement(aut, "state", id=ids[name], name=name)
        ET.SubElement(s, "x").text = str(x)
        ET.SubElement(s, "y").text = str(y)
        if name == "INIT":
            ET.SubElement(s, "initial")
        if name == "ACCEPT":
            ET.SubElement(s, "final")
    for src, dst, reads, writes, moves in generate():
        t = ET.SubElement(aut, "transition")
        ET.SubElement(t, "from").text = ids[src]
        ET.SubElement(t, "to").text = ids[dst]
        for i, (read, write, move) in enumerate(zip(reads, writes, moves), start=1):
            for label, value in (("read", read), ("write", write), ("move", move)):
                ET.SubElement(t, label, tape=str(i)).text = value
    ET.indent(root, space="  ")
    path.parent.mkdir(parents=True, exist_ok=True)
    # Serialización LF idéntica en Windows, macOS y Linux.
    path.write_bytes(ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n")


if __name__ == "__main__":
    build()
    print(f"{len(LAYOUT)} estados, {len(generate())} transiciones.")
