"""Predicción a partir de la descripción inicial, sin simular el JFF."""
from csv import DictReader
from pathlib import Path
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from machine import Machine


def rows(file):
    with (ROOT/file).open(encoding="utf-8", newline="") as fp:
        yield from DictReader(fp, delimiter="\t")


def predict(s):
    """Genera pares (número de pasos físicos de M, fase, coste acumulado de U)."""
    h = re.fullmatch(r"i([01X]*)p([01]+)([AN])(.*)e", s)
    w, q, flag, records = h.groups()
    b = len(q)
    width = 2*b + 6
    if len(records) % width:
        raise ValueError("Longitud de registro incorrecta")
    table = [records[k:k+width] for k in range(0, len(records), width)]
    count = 2*len(w) + 2*b + 5
    position, step = 0, 0
    data = dict(enumerate(w))
    while True:
        yield step, "READY" if flag == "N" else "ACCEPT", count
        if flag == "A":
            break
        sym = data.get(position, "B")
        for i, rec in enumerate(table, start=1):
            differing = next((j for j in range(1, b+1) if q[j-1] != rec[j]), b+1)
            if differing <= b or rec[b+2] != sym:
                count += width + differing
                continue
            flag = rec[-1]
            count += 4*b+8 if flag == "A" else 6*b+10+i*width
            data[position] = rec[b+3]
            position += {"R": 1, "S": 0, "L": -1}[rec[b+4]]
            q = rec[b+5:-1]
            step += 1
            break
        else:
            yield step, "REJECT", count+1
            break


def verify(base, tag, step):
    sources = {r["id"]: predict(r["input"]) for r in rows(base+"inputs.tsv")}
    previous = {}
    n, total = 0, 0
    for r in rows(base+tag):
        k = r["id"]
        requested = int(r[step]), r["phase"]
        for t, p, observed in sources[k]:
            if (t, p) == requested:
                break
            if t > requested[0] or p != "READY":
                raise ValueError((k, requested, t, p))
        else:
            raise ValueError(k)
        if observed != int(r["micro"]):
            raise ValueError((k, requested, observed, r["micro"]))
        n += 1
        previous[k] = observed
    if set(previous) != set(sources):
        raise ValueError("Faltan resultados")
    total = sum(previous.values())
    return dict(inputs=len(sources), checks=n, total_micro=total)


def compare():
    base = ROOT/"comparison/results"
    tables = json.loads((base/"programs.json").read_bytes())
    n, total = 0, 0
    for r in rows("comparison/results/paired.tsv"):
        m = Machine(**tables[r["machine"]])
        w = r["word"] if r["word"] != "lambda" else ""
        for step, phase, cost in predict(m.encode(w)):
            if step > int(r["steps"]):
                raise ValueError(r)
            if phase != "READY":
                break
        if (step, phase, cost) != (int(r["trace_steps"]),
                                  {"A": "ACCEPT", "R": "REJECT"}[r["trace"]],
                                  int(r["trace_micro"])):
            raise ValueError(r)
        total += cost
        n += 1
    return dict(inputs=n, checks=n, total_micro=total)


if __name__ == "__main__":
    result = {
        "baseline": verify("results/", "baseline.tsv", "step"),
        "blocks": verify("alphabet/results/", "boundaries.tsv", "physical_step"),
        "comparison": compare(),
    }
    print(json.dumps(result, indent=2))
