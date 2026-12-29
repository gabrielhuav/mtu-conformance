"""Reproduce delimiter reads with JFLAP 7.1 on both unary panels."""
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
import argparse
import os
import subprocess

from independent.programs import prepared
from observables.check import HASHES, rico, tsv
from v2experiment.unary.study import inputs, ROOT

HERE = Path(__file__).resolve().parent


def check_control(model):
    """Verify the only entry to the right-extension path and the T2 guard alternatives."""
    xml=ET.parse(model)
    names={s.get("id"):s.get("name") for s in xml.iter("state")}
    right={"R1","R2","R3","R4"}
    assert not any(s.find("initial") is not None and s.get("name") in right for s in xml.iter("state"))
    paths={}
    for i,t in enumerate(xml.iter("transition")):
        a,b=names[t.findtext("from")],names[t.findtext("to")]
        if a in right or b in right or a=="F1":
            fields=[t.findtext(f"{tag}[@tape='2']") or "_" for tag in ("read","write","move")]
            paths[i]=(a,b,*fields)
    assert paths=={
        45:("F1","F2","_","x","L"), 46:("F1","F1","0","0","L"), 47:("F1","F2","1","x","L"),
        95:("M3","R1","_","1","R"), 107:("R1","R2","_","0","R"), 108:("R2","R3","_","0","R"),
        109:("R3","R4","_","0","L"), 110:("R4","M6","_","_","R"), 111:("R4","R4","0","0","L"),
        112:("R4","M6","1","1","R"),
    }


def run(jar, model, local, tmp):
    for k,path in (("jar",jar),("rico",model)):
        assert sha256(path.read_bytes()).hexdigest()==HASHES[k], k
    check_control(model)
    primary = inputs(False)[0]
    transfer = list(prepared(local))
    assert len(primary)==204 and len(transfer)==127
    tsv(tmp/"cases.tsv", ["case","word"], ((k,rico(m,w)) for k,m,w,*_ in primary+transfer))
    subprocess.run(["javac","-encoding","UTF-8","-cp",jar,"-d",tmp,
                    ROOT/"comparison/CompareJflap.java",ROOT/"observables/Snapshot.java",
                    ROOT/"architecture/Run.java",HERE.parent/"mechanism/Contact.java",HERE/"Context.java"], check=True)
    subprocess.run(["java","-Djava.awt.headless=true","-Dfile.encoding=UTF-8","-Xmx768m",
                    "-cp",os.pathsep.join(map(str,(tmp,jar))),"Context",model,
                    tmp/"cases.tsv",tmp/"reads.tsv",tmp/"returns.tsv"], check=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar",type=Path,required=True)
    parser.add_argument("--rico",type=Path,required=True)
    parser.add_argument("--local",type=Path)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    with TemporaryDirectory(prefix="f1-reads-") as folder:
        tmp=Path(folder)
        run(args.jar.resolve(),args.rico.resolve(),args.local,tmp)
        for name in ("reads.tsv","returns.tsv"):
            source, archive=tmp/name, HERE/name
            if args.write:
                archive.write_bytes(source.read_text(encoding="utf8").encode("utf8"))
            assert source.read_text(encoding="utf8")==archive.read_text(encoding="utf8")
    from .check import audit
    print(audit())


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
