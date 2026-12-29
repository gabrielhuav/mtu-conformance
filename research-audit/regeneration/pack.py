"""Build a deterministic source-only ZIP from an explicit allowlist."""
from hashlib import sha256
from pathlib import Path
import argparse
import re
import sys
from urllib.parse import quote
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
from comparison.compare import HASHES
from external_suite import FILES as BB, SOURCE
from independent.programs import FILES, HASHES as TABLES, ORIGINS, collection
from rodger.check import DIGEST, URL

SOURCES = """
architecture/Run.java architecture/study.py
comparison/CompareJflap.java comparison/compare.py
external_suite/__init__.py independent/programs.py model/mtu.jff
observables/Snapshot.java observables/check.py
replication/coverage/Coverage.java replication/coverage/check.py
replication/programs.py replication/study_external.py replication/results/variants.tsv
rodger/check.py tools/build.py tools/machine.py tools/study.py tools/TraceJflap.java
v2experiment/selection.py v2experiment/analysis.py v2experiment/flag.py
v2experiment/prototype/Observe.java v2experiment/prototype/study.py
v2experiment/unary/Physical.java v2experiment/unary/study.py
v2experiment/unary/posthoc.py v2experiment/unary/physical.py
v3experiment/context/Context.java v3experiment/context/check.py v3experiment/context/replay.py
v3experiment/mechanism/Contact.java v3experiment/mechanism/check.py v3experiment/mechanism/replay.py
v3experiment/transfer/study.py v3experiment/transfer/extend.py v3experiment/transfer/policies.py
research-audit/rodger/Probe.java research-audit/rodger/run.py research-audit/rodger/plan.md
""".split()
TABLE_PATHS = {
    "architecture/results": "guards edits",
    "v2experiment": "programs",
    "v2experiment/prototype/results": "baseline coverage pairs",
    "v2experiment/unary/external": "baseline clean_exits invalid_exits pairs physical",
    "v3experiment/transfer": "clean pairs extra physical comparisons snapshots",
    "v3experiment/mechanism": "boundaries episodes example",
    "v3experiment/context": "reads returns",
    "research-audit/rodger": "controls pairs violations matched",
}
RICO = ("https://raw.githubusercontent.com/jr-devel/ISC-TEORIA_COMPUTACION/"
        "8531d57b88c3037a2dfdaf05b37d7d3351079f46/Practicas/practica9/automatas/"
        "practica9/mtu/mtu-corregida.jff")


def manifest(files):
    return "".join(f"{sha256(files[name]).hexdigest()}  {name}\n" for name in sorted(files)).encode()


def inputs():
    records = [("core", "JFLAP7.1.jar", HASHES["jar"], "https://www.jflap.org/"),
               ("core", "mtu-corregida.jff", HASHES["rico"], RICO)]
    records.extend(("core", file, digest, SOURCE+file) for file, *_, digest in BB.values())
    records.extend(("core", file, TABLES[file], "https://raw.githubusercontent.com/"+
                    ORIGINS[collection(key)]+quote(file)) for key, file in FILES.items())
    records.append(("probe", "ex9-universal.jff", DIGEST, URL))
    return ("stage\tfilename\tsha256\tsource\n"+"".join("\t".join(row)+"\n" for row in records)).encode()


def build(target):
    files = {name: (ROOT/name).read_bytes() for name in SOURCES}
    for name in ("regenerate.py", "README.md"):
        files[name] = (HERE/name).read_bytes()
    # The adapter reads only the seven input hashes from this path.
    files["independent/plan.md"] = ("# SHA-256 of the seven transducer input files\n\n"+
        "".join(f"{TABLES[name]}  {name}\n" for name in FILES.values())).encode()
    files["INPUTS.tsv"] = inputs()
    expected = {}
    for directory, names in TABLE_PATHS.items():
        for name in names.split():
            path = directory+"/"+name+".tsv"
            expected[path] = (ROOT/path).read_bytes().replace(b"\r\n", b"\n")
    files["EXPECTED.sha256"] = manifest(expected)
    for name, data in files.items():
        if re.search(r"(?i)[\w.+-]+@[\w.-]+\.\w+|[a-z]:[\\/](?:users|documents and settings)[\\/]|/(?:home|Users)/", data.decode("utf8")):
            raise ValueError(f"Personal information check failed for {name}")
    files["SHA256SUMS"] = manifest(files)
    target.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(target, "w") as z:
        for name in sorted(files):
            item = ZipInfo(name, date_time=(2026, 12, 29, 0, 0, 0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            z.writestr(item, files[name], compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(target) as z:
        if z.testzip() or {k:z.read(k) for k in z.namelist()} != files:
            raise ValueError("ZIP verification failed")
    print(target.name, len(files), "files", sha256(target.read_bytes()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE/"IST-v3.1-regeneration.zip")
    build(parser.parse_args().out)
