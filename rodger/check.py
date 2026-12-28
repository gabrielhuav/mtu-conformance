"""Carga de las tres cintas y proyección de vistas de ex9-universal en JFLAP 7.1."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from urllib.request import urlopen
import argparse
import csv
import io
import json
import os
import re
import subprocess

from comparison.compare import HASHES, corpus
from replication.programs import prepared, reference
from replication.study_external import pilot

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
URL = ("https://raw.githubusercontent.com/lawrencelin/JFLAP_v8.0/"
       "08a3189d33d78a55faa98c2106b746b31078489e/files/ex9-universal.jff")
DIGEST = "2540092e7319a0c13f389f31ca5c38b0e7261f4116624a5b4364cb086fe8f2e5"
ALPHABET = "B01X"


def model(path):
    if path is None:
        path = ROOT/"run/ex9-universal.jff"
        if not path.exists():
            with urlopen(URL, timeout=30) as r:
                data = r.read(28000)
            assert sha256(data).hexdigest() == DIGEST
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(data)
    assert sha256(path.read_bytes()).hexdigest() == DIGEST
    return path


def order(m):
    assert len(m.finals)==1 and m.start not in m.finals and m.rules
    return (m.start, *m.finals, *(q for q in m.states if q!=m.start and q not in m.finals))


def encode(m, word):
    m.validate(word)
    states = order(m)

    def field(symbol, domain):
        return "1"*(domain.index(symbol)+1)+"0"
    table = "".join(field(q, states)+field(a,ALPHABET)+field(t,states)+
                    field(y,ALPHABET)+field(d,"LSR") for q,a,y,d,t in m.rules)
    work = "".join(field(a,ALPHABET) for a in word) or "10"
    return table, work, "1"


def group_cases():
    with (ROOT/"comparison/results/paired.tsv").open(encoding="utf8") as f:
        prior = {(r["machine"],r["word"]):r for r in csv.DictReader(f,delimiter="\t")}
    counts = Counter()
    for family, key, m, words in corpus():
        group = "S" if family=="stay" else "LR"
        for w in words:
            prev = prior.pop((key,w or "lambda"))
            ref = list(reference(m,w))
            verdict = ref[-1][1][0]
            assert prev["suite"]==family and prev["direct"]==verdict
            assert prev["steps"]==ref[-1][0]
            for code in ("trace","rico","cs154"):
                assert prev[code]==verdict and prev[code+"_steps"]==prev[
                    "steps_lr" if code=="cs154" else "steps"]
            counts[group] += 1
            yield group, key+"_"+(w or "empty"), m,w,ref,prev
    assert not prior and counts=={"LR":877,"S":32}
    for k,m,w,steps,ref in prepared():
        yield "external",k,m,w,ref,None


def execute(jar, rf, inputs, tmp):
    assert sha256(jar.read_bytes()).hexdigest() == HASHES["jar"]
    subprocess.run(["javac","-encoding","UTF-8","-cp",jar,"-d",tmp,
                    ROOT/"comparison/CompareJflap.java", HERE/"RunBook.java"],check=True)
    src = tmp/"inputs.tsv"
    src.write_bytes("".join("\t".join((k,*tapes))+"\n"
                            for k,tapes in inputs.items()).encode())
    r = subprocess.run(["java","-Xmx512m","-cp",str(jar)+os.pathsep+str(tmp),
                        "RunBook",rf,src],check=True,stdout=subprocess.PIPE)
    groups = defaultdict(list)
    for row in csv.DictReader(io.StringIO(r.stdout.decode("utf8")),delimiter="\t"):
        groups[row["tag"]].append(row)
    assert set(groups)==set(inputs)
    return groups


def project(m,w,row):
    t2, t3 = row["t2"], row["t3"]
    working = t2.strip("_")
    assert re.fullmatch(r"(1{1,4}0)+",working), ("symbols",row)
    groups = list(re.finditer(r"(1+)0",working))
    head = int(row["h2"]) - (len(t2)-len(t2.lstrip("_")))
    index = [x.start() for x in groups].index(head)
    left,right = int(row["left"]), int(row["right"])
    assert len(groups)==max(len(w),1) + left + right, ("interval",row)
    data = ",".join(f"{i-left}:{ALPHABET[len(g[1])-1]}" for i,g in enumerate(groups) if len(g[1])>1)
    # Un blanco separa el estado vigente de cualquier residuo de una codificación larga.
    state = re.match(r"_*(1+)",t3)
    assert state and re.fullmatch(r"[1_]+", t3), ("state",row)
    if row["event"] in ("V","LIMIT","A"):
        assert int(row["h3"]) == state.start(1)+int(row["event"]=="A"), ("cursor",row)
    return order(m)[len(state[1])-1], str(index-left), data


def calculate(jar,rf,out):
    entries = list(group_cases())
    inputs = {k:encode(m,w) for _,k,m,w,_,_ in entries}
    assert len(inputs)==len(entries)==992
    # Calibración del registro del libro, §9.3.2, q1,a3 -> q2,a5,S.
    inputs["book"] = ("101110110111110110","1110","1")
    with TemporaryDirectory() as d:
        results = execute(jar,rf,inputs,Path(d))
    book = results.pop("book")
    assert [r["event"] for r in book]==["V","A"]
    assert book[-1]["t2"].strip("_")=="10111110" and book[-1]["t3"].strip("_")=="11"
    assert int(book[-1]["h2"])==book[-1]["t2"].find("11111")
    summary = dict(sha256=DIGEST,jar=HASHES["jar"],calibration_micro=int(book[-1]["micro"]))
    cases, samples, demos = [], [], []
    for group,k,m,w,ref,old in entries:
        rows = results[k]
        last = rows[-1]
        event = last["event"]
        verdict = {"ACCEPT":"A","REJECT":"R","READY":"LIMIT"}[ref[-1][1]]
        assert event==verdict, (k,verdict,rows[-3:])
        assert len(rows)==len(ref), (k,len(rows),len(ref))
        states = {v:k for k,v in m.codes.items()}
        steps = 0
        for i, (r,expected) in enumerate(zip(rows,ref,strict=True)):
            try:
                decoded = project(m,w,r)
            except Exception as ex:
                raise AssertionError((k,i,r)) from ex
            step,phase,code,head,data,history = expected
            assert decoded==(states[code],head,data), (k,i,decoded,expected,r)
            assert r["event"] == ("V" if i<len(rows)-1 else verdict)
            if r["event"]!="R":
                steps += int(i>0)
            assert steps==int(step)
            samples.append([group,k,r["event"],step,*decoded,r["micro"],r["left"],r["right"]])
        micro = int(last["micro"])
        row = [group,k,verdict,steps,len(rows)-int(event=="R"),micro,
               *([int(old[a+"_micro"]) for a in ("trace","rico","cs154")] if old else [""]*3)]
        cases.append(row)
        if k in {"slide_0101","slide_0000","slide_empty","stay01_0","tour_01"}:
            demos.append([k,*inputs[k],verdict,steps,micro])
    for group in ("LR","S","external"):
        sub = [r for r in cases if r[0]==group]
        summary[group] = dict(cases=len(sub), verdicts=dict(Counter(r[2] for r in sub)),
                              source_steps=sum(r[3] for r in sub),views=sum(r[4] for r in sub),
                              differences=0)
        for j,name in enumerate(("book","trace","rico","cs154"),5):
            if group=="external" and j>5:
                break
            micro = [r[j] for r in sub]
            summary[group][name] = dict(total=sum(micro),median=median(micro),max=max(micro))
    out.mkdir(parents=True,exist_ok=True)
    pilot.tsv(out/"cases.tsv",["group","id","event","steps","views","book_micro",
                               "trace_micro","rico_micro","cs154_micro"],cases)
    pilot.tsv(out/"views.tsv",["group","id","event","step","state","head","data","micro",
                               "left_extensions","right_extensions"],samples)
    pilot.tsv(out/"examples.tsv",["id","T1","T2","T3","event","steps","micro"],demos)
    (out/"summary.json").write_bytes((json.dumps(summary,indent=2)+"\n").encode())
    print(json.dumps(summary))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("jar",type=Path)
    parser.add_argument("--jff",type=Path)
    parser.add_argument("--verify",action="store_true")
    args=parser.parse_args()
    if not __debug__:
        parser.error("Se requieren aserciones activas")
    target=HERE/"results"
    with TemporaryDirectory() as d:
        path=Path(d) if args.verify else target
        calculate(args.jar,model(args.jff),path)
        if args.verify:
            for f in path.iterdir():
                assert (target/f.name).read_bytes()==f.read_bytes(),f.name
            print("Byte-identical")
