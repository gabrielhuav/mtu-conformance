"""Conversión de un JFF sencillo de una cinta a la entrada del intérprete."""
from pathlib import Path
from xml.etree import ElementTree as ET
from sys import argv

from machine import Machine


def from_jff(path):
    doc = ET.parse(path).getroot()
    if doc.findtext("type") != "turing" or doc.findtext("tapes", "1") != "1":
        raise ValueError("Se requiere una MT de una cinta")
    graph = doc.find("automaton")
    if graph is None or any(x.tag not in {"state", "transition", "note"} for x in graph):
        raise ValueError("Usar estados simples, sin bloques ni submáquinas")
    names, initial, finals = {}, [], []
    for state in graph.findall("state"):
        i, name = state.attrib["id"], state.attrib["name"]
        if i in names:
            raise ValueError("Identificador de estado duplicado")
        names[i] = name
        if state.find("initial") is not None:
            initial.append(name)
        if state.find("final") is not None:
            finals.append(name)
    if len(initial) != 1:
        raise ValueError("Se requiere un estado inicial")
    rules = []
    for t in graph.findall("transition"):
        parts = {}
        for label in ("from", "to", "read", "write", "move"):
            nodes = t.findall(label)
            if len(nodes) != 1 or nodes[0].get("tape", "1") != "1":
                raise ValueError("Transición incompleta o multicinta")
            parts[label] = nodes[0].text or ""
        # Una B literal no es el blanco de JFLAP. El blanco tiene su elemento vacío.
        for label in ("read", "write"):
            if parts[label] not in ("0", "1", "X", ""):
                raise ValueError("Se admiten 0, 1, X y blanco XML. Expandir previamente los comodines")
        rules.append((names[parts["from"]], parts["read"] or "B", parts["write"] or "B",
                      parts["move"], names[parts["to"]]))
    m = Machine(tuple(names.values()), initial[0], tuple(finals), tuple(rules))
    m.validate("")
    return m


if __name__ == "__main__":
    if len(argv) not in (2, 3):
        raise SystemExit("Uso: python tools/import_jff.py archivo.jff [palabra]")
    print(from_jff(Path(argv[1])).encode(argv[2] if len(argv) == 3 else ""))
