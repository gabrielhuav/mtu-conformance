"""Compara la proyección de configuraciones observadas en tres intérpretes JFLAP."""
from collections import defaultdict
from dataclasses import dataclass, replace
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import argparse
import csv
import io
import json
import os
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "comparison"))
from compare import (MODES, HASHES, corpus, cs154, lower_stay, ordered,
                     read_machine, require, rico, tsv)


@dataclass(frozen=True)
class View:
    state: str
    relative: tuple  # celdas no blancas, desplazamientos relativos al cabezal
    head: int        # origen reconstruido a partir del crecimiento de la zona representada

    @property
    def absolute(self):
        return tuple((x + self.head, value) for x, value in self.relative)


def raw(field):
    cursor, text = field.split(":", 1)
    return int(cursor), text


def decode(row, m):
    """Devuelve (estado lógico, contenido contiguo, índice del símbolo visitado)."""
    pos, tape = raw(row["data"])
    mode = row["mode"]
    if mode == "trace":
        _, code = raw(row["state"])
        code = code.strip("_")
        require(code in m.codes.values(), "Código binario de estado")
        state = m.states[int(code, 2)]
        require(re.fullmatch("[01X_]+", tape), "Cinta 2")
        return state, tape.replace("_", "B"), pos
    if mode == "rico":
        _, code = raw(row["state"])
        code = code.strip("_")
        states = [m.start, *m.finals] + [q for q in ordered(m) if q != m.start and q not in m.finals]
        require(re.fullmatch("0+", code) and len(code) <= len(states), "Estado Rico")
        state = states[len(code) - 1]
        pos -= len(tape) - len(tape.lstrip("_"))
        tape = tape.strip("_")
        require(re.fullmatch("0{1,4}(10{1,4})*", tape), "Cinta Rico")
        require(0 <= pos < len(tape) and (not pos or tape[pos-1] == "1")
                and tape[pos] == "0", "Cabeza fuera de bloque")
        cells = "".join("01BX"[len(tok)-1] for tok in tape.split("1"))
        return state, cells, tape[:pos].count("1")
    # En CS 154 el bloque final marca el dato con y y el estado con z.
    # La posición de la cabeza física en la salida A/R no es la de M.
    prefix, _, suffix = tape.strip("_").partition("C")
    if row["phase"] != "step":
        require(tape[pos] in "AR" and suffix.endswith(tape[pos]), "Salida de CS 154")
        suffix = suffix[:-1].replace("z", "1")
    require(re.fullmatch("1+", suffix) and len(suffix) <= len(m.states), "Estado CS 154")
    state = ordered(m)[len(suffix) - 1]
    data = re.split("[DN]", prefix, maxsplit=1)[0]
    if row["phase"] != "step":
        data = data.replace("y", "1")
    before, sep, after = data.partition("h")
    require(sep and after, "Marca h de CS 154")
    left = before.split("0") if before else []
    tokens = left + after.split("0")
    require(all(re.fullmatch("1{1,4}", s) for s in tokens), "Bloques CS 154")
    return state, "".join("B01X"[len(s)-1] for s in tokens), len(left)


def observations(batch, m):
    origin, width = None, None
    for row in batch:
        try:
            q, data, pos = decode(row, m)
            if origin is None:
                origin = pos
            else:
                require(len(data) - width in (0, 1), "Cambio de extensión")
                if len(data) > width:
                    require(pos in (0, len(data)-1), "Extensión interior")
                    if pos == 0:
                        origin += 1
            width = len(data)
            contents = tuple((i-pos, x) for i, x in enumerate(data) if x != "B")
            view = View(q, contents, pos-origin)
            if row["mode"] == "trace":
                _, motions = raw(row["moves"])
                require(motions.count("R") - motions.count("L") == view.head, "Movimiento")
            yield view
        except Exception as exc:
            raise ValueError((row["id"], row["mode"], row["micro"], str(exc))) from exc


def reference(m, word):
    out = []
    for step, phase, bits, head, data, _ in m.direct(word):
        if phase == "REJECT":
            continue
        relative = tuple((int(x)-int(head), v) for x, v in
                         (c.split(":") for c in data.split(",") if c))
        out.append(View(m.states[int(bits, 2)], relative, int(head)))
    return out


def collect(paths, tmp):
    jobs, cases = [], {}
    def add(suite, tag, source, actual, word):
        for mode in MODES:
            expand = mode == "cs154" and any(d == "S" for _, _, _, d, _ in source.rules)
            ref = lower_stay(source) if expand else source
            m = lower_stay(actual) if expand else actual
            encoded = {"trace": lambda m, w: m.encode(w), "rico": rico, "cs154": cs154}[mode](m, word)
            jobs.append((tag, mode, paths[mode], encoded))
            cases[tag, mode] = (suite, source, ref, word, expand)
    for suite, name, m, words in corpus():
        for word in words:
            add(suite, name + "_" + (word or "empty"), m, m, word)
    # Alteramos deliberadamente una escritura del programa, manteniendo fijo el oráculo.
    clean = read_machine(ROOT / "examples/recovery.json")
    changed = replace(clean, rules=[["start", "0", "0", "S", "check"], *clean.rules[1:]])
    add("control", "positive", clean, clean, "0")
    add("control", "negative", clean, changed, "0")
    with (tmp / "inputs.tsv").open("w", encoding="utf-8", newline="") as f:
        csv.writer(f, delimiter="\t", lineterminator="\n").writerows(jobs)
    jar = str(paths["jar"])
    subprocess.run(["javac", "-encoding", "UTF-8", "-cp", jar, "-d", str(tmp),
                    str(ROOT / "comparison/CompareJflap.java"), str(HERE / "Snapshot.java")], check=True)
    cmd = ["java", "-Xmx768m", "-Djava.awt.headless=true", "-Dfile.encoding=UTF-8",
           "-cp", str(tmp) + os.pathsep + jar, "Snapshot", str(tmp / "inputs.tsv")]
    result = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, text=True, encoding="utf-8")
    groups = defaultdict(list)
    for row in csv.DictReader(io.StringIO(result.stdout), delimiter="\t"):
        groups[row["id"], row["mode"]].append(row)
    require(set(groups) == set(cases), "Casos faltantes")
    return groups, cases


def run(paths, out):
    for k, path in paths.items():
        require(sha256(path.read_bytes()).hexdigest() == HASHES[k], "Huella incorrecta " + k)
    with TemporaryDirectory() as td:
        groups, cases = collect(paths, Path(td))
    paired = ROOT / "comparison/results/paired.tsv"
    with paired.open(encoding="utf-8") as f:
        history = {r["machine"]+"_"+("empty" if r["word"] == "lambda" else r["word"]): r
                   for r in csv.DictReader(f, delimiter="\t")}
    results, examples = [], []
    for (tag, mode), (suite, source, m, word, expanded) in cases.items():
        batch = groups[tag, mode]
        expected = reference(m, word)
        phase = "A" if expected[-1].state in m.finals else "R"
        require(batch[-1]["phase"] == phase, "Veredicto incorrecto")
        snapshots = list(observations(batch, m))
        # El estado final ACCEPT del prototipo es también la última frontera.
        # Los otros intérpretes siempre tienen una lectura terminal adicional.
        actual = snapshots[:-1]
        if mode == "trace" and phase == "A":
            actual = snapshots
        require(len(actual) == len(expected), ("Longitud de la traza", tag, mode))
        if suite != "control":
            require(batch[-1]["micro"] == history[tag][mode + "_micro"], "Micropasos " + tag)
        fields = ("state", "relative", "head", "absolute")
        wrong = [i for i, (a, b) in enumerate(zip(expected, actual)) if a != b]
        # Sólo compilamos familias en las que cada regla original ejecuta S.
        # Tras R,L el estado auxiliar queda atrás. Se recobra una vista de M.
        if expanded:
            require(all(d == "S" for _, _, _, d, _ in source.rules), "Mezcla de movimientos")
        aligned = actual[::2] if expanded else actual
        normal = reference(source, word)
        require(len(aligned) == len(normal), "Alineación inválida")
        diff_source = [i for i, (a, b) in enumerate(zip(normal, aligned)) if a != b]
        require(diff_source == ([1] if tag == "negative" else []), ("Paso fuente", tag, mode))
        final = snapshots[-1]
        results.append([suite, tag, mode, int(expanded), len(actual), len(wrong), wrong[0] if wrong else "",
                        len(aligned), len(diff_source), diff_source[0] if diff_source else "",
                        *(int(getattr(normal[-1], k) != getattr(final, k)) for k in fields)])
        if suite == "control" or tag in ("slide_0101", "tour_01", "stayB1_empty"):
            def show(t):
                return ",".join(f"{i}:{x}" for i,x in t) or "empty"
            for i, (a, b, row) in enumerate(zip(expected, actual, batch)):
                examples.append([tag, mode, i, row["micro"], a.state, b.state, a.head, b.head,
                                 show(a.relative), show(b.relative)])
    out.mkdir(parents=True, exist_ok=True)
    tsv(out / "observations.tsv", ["suite", "id", "mode", "expanded", "views", "diff_views", "first_diff",
        "source_views", "source_diff_views", "first_source_diff",
        "end_state_diff", "end_relative_diff", "end_head_diff", "end_absolute_diff"], results)
    tsv(out / "examples.tsv", ["id", "mode", "step", "micro", "expected_state", "state",
        "expected_head", "head", "expected_relative", "relative"], examples)
    report = {}
    for section in ("native", "stay", "control"):
        report[section] = {}
        for mode in MODES:
            g = [r for r in results if r[2] == mode and
                 (r[0] not in ("stay", "control") if section == "native" else r[0] == section)]
            report[section][mode] = {"runs": len(g), "views": sum(r[4] for r in g),
                                     "different_views": sum(r[5] for r in g),
                                     "source_views": sum(r[7] for r in g),
                                     "source_diff_views": sum(r[8] for r in g),
                                     "different_terminals": sum(any(r[10:]) for r in g)}
    (out / "summary.json").write_bytes((json.dumps(report, indent=2)+"\n").encode())
    print(json.dumps(report))
    for row in results:
        if row[1] == "negative":
            require(row[6] == 1 and not any(row[10:]), ("Fallo no detectado", row))
        else:
            require(not row[5] and not any(row[10:]), ("Diferencia", row))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for key in ("jar", "rico", "cs154"):
        ap.add_argument("--" + key, type=Path, required=True)
    ap.add_argument("--out", type=Path, default=HERE / "results")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    files = dict(jar=args.jar, rico=args.rico, cs154=args.cs154, trace=ROOT / "model/mtu.jff")
    if args.verify:
        with TemporaryDirectory() as folder:
            run(files, Path(folder))
            for p in Path(folder).iterdir():
                require(p.read_bytes() == (args.out / p.name).read_bytes(), "Diferencias en " + p.name)
            print("Resultados idénticos byte por byte.")
    else:
        run(files, args.out)
