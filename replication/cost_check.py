"""Prueba posterior de la predicción d1b801a sobre la elección de una regla."""
from pathlib import Path
import argparse
import csv
import json
from tempfile import TemporaryDirectory
from .programs import prepared
from .study_external import RESULTS, digest, pilot, run, variants, MODEL_HASH
from proof.cost import predict

HERE = Path(__file__).parent
OP = "read_0B_BACK"


def check(jar, dest):
    assert digest(pilot.MODEL) == MODEL_HASH
    assert digest(jar) == json.loads((RESULTS/"summary.json").read_text())["jar"]
    with (HERE/"coverage/coverage.tsv").open(encoding="utf8") as f:
        observed = {r["case"]:int(r["hits"]) for r in csv.DictReader(f,delimiter="\t")
                    if r["variant"]==OP}
    cases = list(prepared())
    inputs = {k:m.encode(w) for k,m,w,_,ref in cases}
    cat = {k:w for k,w in inputs.items() if k.startswith("cat_")}
    with TemporaryDirectory() as d:
        tmp = Path(d)
        path = tmp/"input.tsv"
        pilot.tsv(path, ["id","input"], inputs.items())
        clean = run(jar, pilot.MODEL, path, tmp)
        folder = tmp/"variants"
        variants(folder)
        pilot.tsv(path, ["id","input"], cat.items())
        mutant = run(jar, folder/(OP+".jff"), path, tmp)
    nclean = ncat = 0
    rows = []
    for k,m,w,_,ref in cases:
        estimate = predict(inputs[k])
        clean_trace = clean[k]
        assert [s for s,_ in clean_trace] == ref
        for cfg,count in clean_trace:
            assert (int(cfg[0]), cfg[1], count) == next(estimate), k
            nclean += 1
        if k not in cat:
            continue
        assert m.rules[6:9] == (("3","0","1","L","4"),("3","1","1","R","3"),
                                ("3","B","1","L","4"))
        assert len(m.codes["3"]) == 3
        hits = 0
        for i, ((x,cost), (y,alt)) in enumerate(zip(clean_trace, mutant[k], strict=True)):
            assert x == y, (k,i)
            if i:
                _,phase,q,head,cells,_ = ref[i-1]
                positions = {v.split(":")[0] for v in cells.split(",") if v}
                hits += int(phase=="READY" and q==m.codes["3"] and head not in positions)
            assert cost-alt == 56*hits, (k, i, cost, alt, hits)
            ncat += 1
        assert hits == observed[k]
        rows.append([k, ref[-1][1], hits, cost, alt, 56*hits, cost-alt])
    assert len(rows)==18 and nclean==1140
    pilot.tsv(dest, ["case","phase","activations","base","variant","predicted_gap","observed_gap"], rows)
    print("Clean", nclean, "cat", ncat, "hits", sum(r[2] for r in rows), "gap",sum(r[-1] for r in rows))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("jar",type=Path)
    p.add_argument("--verify",action="store_true")
    args=p.parse_args()
    if not __debug__:
        p.error("Se requieren aserciones activas")
    target=HERE/"cost.tsv"
    with TemporaryDirectory() as d:
        f=Path(d)/"cost.tsv"
        check(args.jar,f)
        if args.verify:
            assert target.read_bytes()==f.read_bytes()
        else:
            target.write_bytes(f.read_bytes())
