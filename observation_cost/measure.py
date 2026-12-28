"""Recompute tabulations or launch five fresh JVMs. Recorded files are read-only by default."""
from pathlib import Path
from statistics import median, quantiles
from tempfile import TemporaryDirectory
import os, argparse, json, csv, subprocess, hashlib

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/"observation_cost"
MODES=("last","ends","even","all")
ORDERS=((0,1,3,2),(1,2,0,3),(2,3,1,0),(3,0,2,1))

def run(jar,out):
    expected=json.loads((ROOT/"results/summary.json").read_text(encoding="utf8"))
    assert hashlib.sha256(jar.read_bytes()).hexdigest()==expected["jflap_sha256"]
    assert hashlib.sha256((ROOT/"model/mtu.jff").read_bytes()).hexdigest()==expected["model_sha256"]
    out.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory() as d:
        subprocess.run(["javac","-encoding","UTF-8","-d",d,"-cp",jar,
                        ROOT/"tools/TraceJflap.java",HERE/"Observe.java"],check=True)
        for fork in range(1,6):
            r=subprocess.run(["java","-Xms512m","-Xmx512m","-cp",str(jar)+os.pathsep+d,"Observe"],
                             cwd=ROOT,capture_output=True,check=True)
            (out/f"times{fork}.tsv").write_bytes(r.stdout.replace(b"\r\n",b"\n"))

def stats(out):
    blocks=[]
    for fork in range(1,6):
        with (out/f"times{fork}.tsv").open(encoding="utf8") as f:
            rows=list(csv.DictReader(f,delimiter="\t"))
        assert len(rows)==48
        for i in range(12):
            group=rows[4*i:4*i+4]
            for j,r in enumerate(group):
                assert (int(r["block"]),int(r["position"]),r["mode"])==(i,j,MODES[ORDERS[i%4][j]])
                assert r["cases"]=="759" and r["micro"]=="136629"
            blocks.append({r["mode"]:r for r in group})
    result={}
    for m in MODES:
        assert len({b[m]["views"] for b in blocks})==1
        d=result[m]={"views":int(blocks[0][m]["views"])}
        for field in ["wall_ns","cpu_ns","allocated_bytes"]:
            xs=[int(b[m][field])/1e6 for b in blocks]
            diffs=[100*(int(b[m][field])/int(b["last"][field])-1) for b in blocks]
            d[field]={"median_scaled":round(median(xs),4),
                      "paired_pct_quartiles":[round(p,4) for p in quantiles(diffs,n=4,method="inclusive")],
                      "fork_medians_pct":[round(median(diffs[i:i+12]),4) for i in range(0,60,12)]}
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--jar",type=Path)
    p.add_argument("--verify",action="store_true")
    a=p.parse_args()
    if not __debug__ or (a.jar and a.verify):
        p.error("Use --verify for the archived data or --jar for fresh measurements. Enable assertions.")
    out=HERE/"results"
    if a.jar:
        out=ROOT/"run/timing-replication"
        run(a.jar.resolve(),out)
    data=stats(out)
    print(json.dumps(data,indent=2))
    if a.verify:
        assert data==json.loads((out/"summary.json").read_text(encoding="utf8"))
