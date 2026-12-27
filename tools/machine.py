"""Entrada, codificador y oráculo directo. B es blanco, X es una marca de trabajo."""
from dataclasses import dataclass
import json
from pathlib import Path
import sys

SYMBOLS = "01XB"
DELTAS = {"L": -1, "R": 1, "S": 0}
LIMIT = 20


@dataclass(frozen=True)
class Machine:
    states: tuple
    start: str
    finals: tuple
    rules: tuple  # (origen, leído, escrito, movimiento, destino)

    @property
    def codes(self):
        width = max(1, (len(self.states)-1).bit_length())
        return {name: format(i, "0%db" % width) for i, name in enumerate(self.states)}

    def validate(self, word):
        if any(not isinstance(q, str) or not q for q in self.states):
            raise ValueError("Nombre de estado inválido")
        if len(set(self.states)) != len(self.states) or self.start not in self.states:
            raise ValueError("Estado duplicado o inicio desconocido")
        if not set(self.finals) <= set(self.states) or len(set(self.finals)) != len(self.finals):
            raise ValueError("Estado final desconocido o repetido")
        if not isinstance(word, str) or set(word) - set("01X"):
            raise ValueError("La palabra usa 0, 1 y X. Para la vacía usar la cadena vacía")
        keys = set()
        for q, a, b, d, target in self.rules:
            if q not in self.states or target not in self.states or q in self.finals:
                raise ValueError("Estado desconocido o salida de un estado terminal")
            if a not in tuple(SYMBOLS) or b not in tuple(SYMBOLS) or d not in DELTAS:
                raise ValueError("Símbolo o dirección no admitidos")
            if (q, a) in keys:
                raise ValueError("Dos reglas para la misma clave")
            keys.add((q, a))

    def encode(self, word):
        self.validate(word)
        codes = self.codes
        def tagged(q):
            return codes[q] + ("A" if q in self.finals else "N")
        records = ["r"+codes[q]+"c"+a+b+d+tagged(t) for q, a, b, d, t in self.rules]
        return "i"+word+"p"+tagged(self.start)+"".join(records)+"e"

    def direct(self, word):
        """Semántica independiente del JFF sobre una cinta dispersa indexada por enteros."""
        self.validate(word)
        rules = {(q, a): (b, d, t) for q, a, b, d, t in self.rules}
        tape, head, q, trace = dict(enumerate(word)), 0, self.start, ""
        while True:
            data = ",".join(f"{x}:{tape[x]}" for x in sorted(tape))
            phase = "ACCEPT" if q in self.finals else "READY"
            yield (str(len(trace)), phase, self.codes[q], str(head), data, trace)
            if phase == "ACCEPT" or len(trace) == LIMIT:
                return
            rule = rules.get((q, tape.get(head, "B")))
            if rule is None:
                yield (str(len(trace)), "REJECT", self.codes[q], str(head), data, trace)
                return
            b, d, q = rule
            if b == "B":
                tape.pop(head, None)
            else:
                tape[head] = b
            head += DELTAS[d]
            trace += d


def read_machine(path):
    return Machine(**json.loads(Path(path).read_text(encoding="utf-8")))


if __name__ == "__main__":
    if not 2 <= len(sys.argv) <= 3:
        sys.exit("Uso: python tools/machine.py examples/slide225.json [palabra]")
    machine = read_machine(sys.argv[1])
    print(machine.encode(sys.argv[2] if len(sys.argv) == 3 else ""))
