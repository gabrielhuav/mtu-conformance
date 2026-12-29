"""Rerun both teaching programs on a common finite domain. CPython 3.12, JDK 21."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from io import StringIO
from itertools import product
import os
from pathlib import Path
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from comparison import compare as c
from observables import check as obs
from rodger import check as rf
from proof.cost import predict

MODES = ("trace", "rico", "cs154", "book")
PROGRAMS = ("slide", "exact")
WORDS = ["".join(w) for n in range(9) for w in product("01", repeat=n)]
SOURCES = {
    "rico": "https://raw.githubusercontent.com/jr-devel/ISC-TEORIA_COMPUTACION/"
            "8531d57b88c3037a2dfdaf05b37d7d3351079f46/Practicas/practica9/automatas/"
            "practica9/mtu/mtu-corregida.jff",
    "cs154": "https://raw.githubusercontent.com/lyhng/universal-tm/"
             "1ddbfb780541eb80e6a4495e223e36cb0e985773/src/main.jff",
    "book": rf.URL,
}
DIGESTS = dict(c.HASHES, book=rf.DIGEST)
CONTROL = "01"


def tsv(path, rows):
    with path.open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def sources(args, tmp):
    result = {"trace": ROOT/"model/mtu.jff", "jar": args.jar.resolve()}
    for name, url in SOURCES.items():
        if (local := getattr(args, name)):
            path = local.resolve()
        else:
            path = tmp/(name+".jff")
            with urlopen(url, timeout=40) as response:
                path.write_bytes(response.read(2_000_000))
        result[name] = path
    for name, path in result.items():
        if sha256(path.read_bytes()).hexdigest() != DIGESTS[name]:
            raise ValueError("Unexpected input digest for "+name)
    return result


def write_jobs(path, lines):
    with path.open("w", encoding="utf8", newline="") as f:
        csv.writer(f, delimiter="\t", lineterminator="\n").writerows(lines)


def run(paths, tmp, cases):
    """Run ordinary one-tape JFFs, three Snapshot readers and the book reader."""
    jar = str(paths["jar"])
    subprocess.run(["javac", "-encoding", "UTF-8", "-cp", jar, "-d", tmp,
                    ROOT/"comparison/CompareJflap.java", ROOT/"observables/Snapshot.java",
                    ROOT/"rodger/RunBook.java"], check=True)

    def java(cls, *args):
        cmd = ["java", "-Xmx768m", "-Djava.awt.headless=true", "-Dfile.encoding=UTF-8",
               "-cp", str(tmp)+os.pathsep+jar, cls, *args]
        res = subprocess.run(cmd, check=True, capture_output=True, timeout=420)
        return list(csv.DictReader(StringIO(res.stdout.decode("utf8")), delimiter="\t"))

    direct = [("id", "mode", "model", "input")]
    triple, book, sizes = [], [], {}
    for name in PROGRAMS:
        c.ordinary(cases[name+"_empty"][0], tmp/(name+".jff"))
    for tag, (m, w) in cases.items():
        name = tag.split("_")[0]
        if name in PROGRAMS:
            direct.append((tag, "direct", tmp/(name+".jff"), w))
        for mode, encoding in zip(MODES[:3], (m.encode(w), c.rico(m,w), c.cs154(m,w)), strict=True):
            triple.append((tag, mode, paths[mode], encoding))
            sizes[tag, mode] = len(encoding)
        triple_input = rf.encode(m,w)
        book.append((tag, *triple_input))
        sizes[tag, "book"] = sum(map(len, triple_input))

    for name, rows in (("direct",direct), ("triple",triple), ("book",book)):
        write_jobs(tmp/name, rows)
    rows = java("CompareJflap", tmp/"direct")
    ordinary = {r["id"]:r for r in rows}
    assert len(ordinary) == len(rows) == len(direct)-1
    groups = defaultdict(list)
    for row in java("Snapshot", tmp/"triple"):
        groups[row["id"],row["mode"]].append(row)
    for row in java("RunBook", paths["book"], tmp/"book"):
        groups[row["tag"],"book"].append(row)
    assert set(groups) == set(sizes)
    return ordinary, groups, sizes


def decode(m, w, mode, rows):
    if mode == "book":
        result = []
        for r in rows:
            q, h, cells = rf.project(m, w, r)
            relative = tuple((int(i)-int(h),a) for i,a in
                             (token.split(":") for token in cells.split(",") if token))
            result.append(obs.View(q,relative,int(h)))
        phases = [r["event"] for r in rows]
        assert set(phases[:-1]) <= {"V"}
    else:
        result = list(obs.observations(rows,m))
        phases = [r["phase"] for r in rows]
        assert set(phases[:-1]) <= {"step"}
    end = phases[-1]
    assert end in ("A", "R")
    boundary = end=="A" and mode in ("trace","book")
    views = result if boundary else result[:-1]
    assert len(views)>0
    times = [int(r["micro"]) for r in rows]
    assert times==sorted(set(times))
    assert result[-1]==views[-1], ("exit changed the last source configuration",mode,w)
    if mode == "trace":
        for i,row in enumerate(rows):
            pos,trace=obs.raw(row["moves"])
            moves=trace.strip("_")
            assert min(i,len(views)-1)==pos==len(moves)
            assert set(moves)<=set("LR")
            if i<len(views):
                assert moves=="".join("R" if v.head>u.head else "L" for u,v in zip(views[:i],views[1:i+1]))
    return end, views, times


def cells(row):
    return ",".join(f"{i}:{a}" for i,a in row.absolute) or "-"


def materialize(args, tmp, out):
    from dataclasses import replace
    paths = sources(args, tmp)
    programs = {name:m for _,name,m,_ in c.corpus() if name in PROGRAMS}
    assert tuple(programs)==PROGRAMS
    cases = {name+"_"+(w or "empty"):(m,w) for name,m in programs.items() for w in WORDS}
    # Calibration only. The first rule now writes 1. Both programs still accept 01.
    slide = programs["slide"]
    cases["calibration_01"] = (replace(slide,rules=[["q1","0","1","R","q2"],*slide.rules[1:]]),CONTROL)
    direct, groups, sizes = run(paths,tmp,cases)
    runs, data, calibration = [], [], []
    for tag,(m,w) in cases.items():
        name = tag.split("_")[0]
        expected = obs.reference(m,w)
        end = "A" if expected[-1].state in m.finals else "R"
        n = len(expected)-1
        target = "A" if w.endswith("1") and set(w[:-1])=={"0"} else "R"
        if name in PROGRAMS:
            assert (direct[tag]["verdict"],direct[tag]["steps"],direct[tag]["micro"])==(end,str(n),str(n))
        else:
            original = obs.reference(slide,w)
        for mode in MODES:
            observed, views, times = decode(m,w,mode,groups[tag,mode])
            assert end==observed and expected==views, (tag,mode,end,observed,expected,views)
            if name not in PROGRAMS:
                diffs = [i for i,(a,b) in enumerate(zip(original,views,strict=True)) if a!=b]
                assert end=="A" and diffs==[1,2]
                calibration.append(dict(interpreter=mode,word=w,verdict=observed,steps=n,
                                        first_diff=diffs[0],last_diff=diffs[-1],
                                        clean_data=cells(original[1]),changed_data=cells(views[1])))
                continue
            run_id = dict(program=name, word=w or "lambda", interpreter=mode)
            runs.append(dict(**run_id,target=target,direct=end,verdict=observed,actions=n,
                             boundaries=len(views),input_symbols=sizes[tag,mode],
                             first=times[0],last=times[len(views)-1],exit=times[-1]))
            for step,(v,t) in enumerate(zip(views,times[:len(views)],strict=True)):
                data.append(dict(**run_id,step=step,micro=t,state=v.state,head=v.head,data=cells(v)))
    tsv(out/"runs.tsv",runs)
    tsv(out/"views.tsv",data)
    tsv(out/"calibration.tsv",calibration)


def analyze(folder):
    """Offline audit from the projected boundaries, without XML or the Java engine."""
    runs=read(folder/"runs.tsv")
    keys={(name,w or "lambda",mode) for name in PROGRAMS for w in WORDS for mode in MODES}
    groups=defaultdict(list)
    def key(r):
        return r["program"], r["word"], r["interpreter"]
    for r in read(folder/"views.tsv"):
        groups[key(r)].append(r)
    assert len(runs)==len(keys) and set(map(key,runs))==set(groups)==keys
    programs={name:m for _,name,m,_ in c.corpus() if name in PROGRAMS}
    old={(r["machine"],r["word"]):r for r in read(ROOT/"comparison/results/paired.tsv")}
    book={r["id"]:r for r in read(ROOT/"rodger/results/cases.tsv")}
    paired={r["word"]:r for r in read(ROOT/"research-audit/course/both.tsv")}
    overlap=Counter()
    for r in runs:
        name,word,mode=key(r)
        w="" if word=="lambda" else word
        m=programs[name]
        sequence=list(m.direct(w))
        verdict=sequence[-1][1][0]
        assert verdict in ("A","R")
        values=[x for x in sequence if x[1]!="REJECT"]
        observed = groups[key(r)]
        for j,(item,row) in enumerate(zip(values,observed,strict=True)):
            step,_,bits,h,data,_=item
            assert (row["step"],row["state"],row["head"],row["data"])==(
                step,m.states[int(bits,2)],h,data or "-")
            if j: assert int(row["micro"])>int(observed[j-1]["micro"])
        assert r["first"]==observed[0]["micro"] and r["last"]==observed[-1]["micro"]
        assert (int(r["exit"])==int(r["last"]))==(mode in ("book","trace") and verdict=="A")
        assert int(r["exit"])>=int(r["last"])
        assert r["target"]==paired[word]["target"]==("A" if w.endswith("1") and set(w[:-1])=={"0"} else "R")
        assert r["direct"]==r["verdict"]==paired[word][name+"_direct"]==verdict
        assert int(r["actions"])==int(r["boundaries"])-1==len(values)-1==int(paired[word][name+"_steps"])
        if (name,word) in old:
            overlap[name,mode]+=1
            previous=book[name+"_"+(w or "empty")] if mode=="book" else old[name,word]
            assert r["exit"]==previous[mode+"_micro"]
        encodings={"trace":m.encode(w), "cs154":c.cs154(m,w), "rico":c.rico(m,w)}
        input_size=sum(map(len,rf.encode(m,w))) if mode=="book" else len(encodings[mode])
        assert int(r["input_symbols"])==input_size
        if mode=="trace":
            assert r["exit"]==paired[word][name+"_micro"]
            predicted=list(predict(encodings[mode]))
            physical=[int(row["micro"]) for row in observed]
            if verdict=="R":
                physical.append(int(r["exit"]))
            assert [x[2] for x in predicted]==physical
            assert predicted[-1][1][0]==verdict and physical[0]==2*len(w)+9
    for mode in MODES:
        assert (overlap["slide",mode],overlap["exact",mode])==(511,63)
    controls=read(folder/"calibration.tsv")
    assert len(controls)==4 and {r["interpreter"] for r in controls}==set(MODES)
    for r in controls:
        assert tuple(r.values())[1:]==("01","A","2","1","2","0:0,1:1","0:1,1:1")
    summary=[]
    for name,mode in product(PROGRAMS,MODES):
        rows=[r for r in runs if r["program"]==name and r["interpreter"]==mode]
        total=lambda k:sum(int(r[k]) for r in rows)
        costs=[int(r["exit"]) for r in rows]
        row=dict(program=name,interpreter=mode,runs=len(rows),accepts=sum(r["verdict"]=="A" for r in rows),
                 actions=total("actions"),boundaries=total("boundaries"),
                 task_errors=sum(r["target"]!=r["verdict"] for r in rows),
                 simulation_errors=sum(r["direct"]!=r["verdict"] for r in rows),
                 input_symbols=total("input_symbols"),setup=total("first"),
                 between=total("last")-total("first"),finish=total("exit")-total("last"),
                 transitions=sum(costs),median=median(costs),maximum=max(costs))
        summary.append(row)
    lookup={key(r):r for r in runs}
    charges=[]
    for mode in MODES:
        grouped=defaultdict(list)
        for w in WORDS:
            a,b=[lookup[name,w or "lambda",mode] for name in PROGRAMS]
            label=a["verdict"]+b["verdict"]
            diff=int(b["exit"])-int(a["exit"])
            assert int(b["actions"])-int(a["actions"])==int(label=="AA")
            if mode=="trace":
                assert diff=={"RR":11,"AR":83,"AA":85}[label]
            grouped[label].append(diff)
        assert {k:len(v) for k,v in grouped.items()}=={"RR":264,"AR":240,"AA":7}
        for label in ("RR","AR","AA"):
            values=grouped[label]
            charges.append(dict(interpreter=mode,slide_exact=label,count=len(values),
                                minimum=min(values),median=median(values),maximum=max(values),
                                distinct=len(set(values)),total=sum(values)))
    return summary,charges


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("--jar",type=Path)
    for key in SOURCES:
        p.add_argument("--"+key,type=Path,help="Use local pinned JFF instead of temporary download")
    p.add_argument("--out",type=Path,help="Write a fresh set of results to a new directory")
    args=p.parse_args()
    if not __debug__:sys.exit("Keep assertions enabled.")
    if not args.jar and args.out:p.error("--out requires --jar")
    with TemporaryDirectory() as d:
        temp=Path(d)
        results=HERE
        if args.jar:
            results=args.out or temp/"results"
            results.mkdir(exist_ok=False, parents=True)
            materialize(args,temp,results)
        summary,charges=analyze(results)
        for name,items in [("summary.tsv",summary),("differences.tsv",charges)]:
            tsv(temp/name,items)
            if args.jar:
                (results/name).write_bytes((temp/name).read_bytes())
            if args.out is None:
                assert (HERE/name).read_bytes()==(temp/name).read_bytes(),name
        if args.out is None and args.jar:
            for name in ("runs.tsv","views.tsv","calibration.tsv"):
                assert (HERE/name).read_bytes()==(results/name).read_bytes(),name
        print((temp/"summary.tsv").read_text(encoding="utf8"),end="")


if __name__=="__main__":
    main()
