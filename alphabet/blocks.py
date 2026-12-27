"""Traducción de alfabetos finitos etiquetados a la máquina física de tools/machine.py."""
from dataclasses import asdict, dataclass
from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from machine import Machine


def labels(seq, what):
    if not isinstance(seq, (tuple, list)) or any(not isinstance(x, str) or not x for x in seq):
        raise ValueError(f"{what} requiere una lista de etiquetas no vacías")
    if len(seq) != len(set(seq)):
        raise ValueError(f"Etiquetas repetidas en {what}")


@dataclass(frozen=True)
class Logical:
    alphabet: tuple
    blank: str
    states: tuple
    start: str
    finals: tuple
    rules: tuple

    def validate(self):
        labels(self.alphabet, "alphabet")
        labels(self.states, "states")
        labels(self.finals, "finals")
        if self.blank not in self.alphabet or self.start not in self.states:
            raise ValueError("Blanco o estado inicial desconocido")
        states, alphabet, finals = set(self.states), set(self.alphabet), set(self.finals)
        if not finals <= states:
            raise ValueError("Estado final desconocido")
        keys = set()
        if not isinstance(self.rules, (tuple, list)):
            raise ValueError("rules requiere una lista de transiciones")
        for rule in self.rules:
            if not isinstance(rule, (tuple, list)) or len(rule) != 5 or not all(
                    isinstance(x, str) for x in rule):
                raise ValueError("Cada regla debe tener cinco campos de texto")
            q, read, write, move, dest = rule
            if q not in states or q in finals or dest not in states:
                raise ValueError("Estado desconocido o salida de un estado final")
            if read not in alphabet or write not in alphabet or move not in ("L", "R", "S"):
                raise ValueError("Símbolo o dirección desconocidos")
            if (q, read) in keys:
                raise ValueError("Transición duplicada para un estado y símbolo")
            keys.add((q, read))


@dataclass
class Compiled:
    physical: Machine
    blank: str
    codes: dict
    boundaries: dict  # nombre físico -> nombre lógico
    dead: dict        # nombre de D_q -> q

    @property
    def width(self):
        return len(self.codes[self.blank])

    def pack(self, word):
        if not isinstance(word, (tuple, list)) or any(
                not isinstance(a, str) or a not in self.codes or a == self.blank for a in word):
            raise ValueError("La palabra es una lista de símbolos del alfabeto sin blanco")
        return "".join(self.codes[a] for a in word)

    def encode(self, word):
        return self.physical.encode(self.pack(word))

    def unpack(self, cells):
        """Cinta dispersa con claves enteras. Una celda física ausente es un blanco."""
        b = self.width
        labels_by_code = {code: a for a, code in self.codes.items()}
        decoded = {}
        for j in sorted({i // b for i in cells}):
            code = "".join(cells.get(j*b+i, "B") for i in range(b))
            if code not in labels_by_code:
                raise ValueError(f"Bloque inválido en {j}: {code}")
            a = labels_by_code[code]
            if a != self.blank:
                decoded[j] = a
        return decoded

    def decode(self, phase, state, head, cells):
        """Proyecta una frontera física a (fase, estado lógico, cabeza lógica, cinta)."""
        j, offset = divmod(head, self.width)
        if phase == "REJECT":
            if state not in self.dead or offset != self.width - 1:
                raise ValueError("Rechazo fuera del extremo derecho de D_q")
            q = self.dead[state]
        else:
            expected = "ACCEPT" if state in self.physical.finals else "READY"
            if state not in self.boundaries or offset != 0 or phase != expected:
                raise ValueError("La configuración no está en una frontera lógica")
            q = self.boundaries[state]
        return phase, q, j, self.unpack(cells)


def compile_machine(source):
    source.validate()
    b = max(1, (len(source.alphabet)-1).bit_length())
    codes = {source.blank: "B"*b}
    for a in source.alphabet:
        if a != source.blank:
            codes[a] = format(len(codes), f"0{b}b")
    names = {q: f"Q{i}" for i, q in enumerate(source.states)}
    states = dict.fromkeys(names.values())
    delta = {(q, x): (y, d, t) for q, x, y, d, t in source.rules}
    dead, rules = {}, {}

    def add(src, old, new, move, dst):
        states.setdefault(dst)
        rule = (src, old, new, move, dst)
        if rules.setdefault((src, old), rule) != rule:
            raise ValueError("Conflicto en el árbol de lectura o una transición compartida")

    for q, entry in names.items():
        if q in source.finals:
            continue
        for idx, (x, old) in enumerate(codes.items()):
            rule = delta.get((q, x))
            leaf = f"W{entry}_{idx}_0" if rule else f"D{entry}"
            # Cada prefijo se comparte. La última lectura deja la cabeza a la derecha.
            here = entry
            for i, bit in enumerate(old, start=1):
                dst = leaf if i == b else f"R{entry}_{old[:i]}"
                add(here, bit, bit, "S" if i == b else "R", dst)
                here = dst
            if not rule:
                dead[leaf] = q
                continue
            y, direction, target = rule
            end = names[target]
            # El bloque leído sigue intacto. Se conoce el bit que se va a sustituir.
            for i, pos in enumerate(reversed(range(b))):
                dst = f"W{entry}_{idx}_{i+1}" if pos else (
                    end if direction == "S" else f"M{direction}{end}_{b}")
                add(here, old[pos], codes[y][pos], "L" if pos else "S", dst)
                here = dst
            if direction != "S":
                # Un solo camino por destino y dirección, independiente del contenido.
                for remaining in range(b-1, -1, -1):
                    dst = f"M{direction}{end}_{remaining}" if remaining else end
                    for bit in "01B":
                        add(here, bit, bit, direction, dst)
                    here = dst
    machine = Machine(tuple(states), names[source.start], tuple(names[q] for q in source.finals),
                      tuple(rules.values()))
    machine.validate("")
    return Compiled(machine, source.blank, codes, {v: k for k, v in names.items()}, dead)


def load(path):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    word = data.pop("word", [])
    return Logical(**data), word


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--word", type=json.loads, help="Lista JSON de etiquetas de entrada")
    parser.add_argument("--emit", choices=("input", "physical", "word", "map"), default="input")
    args = parser.parse_args()
    logical, tokens = load(args.source)
    program = compile_machine(logical)
    if args.word is not None:
        tokens = args.word
    bits = program.pack(tokens)
    if args.emit == "physical":
        print(json.dumps(asdict(program.physical), indent=2))
    elif args.emit == "map":
        print(json.dumps(dict(symbols=program.codes, boundaries=program.boundaries,
                              dead=program.dead, states=program.physical.codes), indent=2))
    elif args.emit == "word":
        print(bits)
    else:
        print(program.physical.encode(bits))
