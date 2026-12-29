"""Build and test the deterministic offline archive from a repository checkout."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEST = HERE / "MTU-4.1-results.zip"

# Only text sources, data and prose from these study folders.
STUDY = {
    "port": "match.go check.py design.md records.csv summary.json README.md",
    "tool": "audit.py test.py example.csv README.md",
    "paired": "study.py bounds.py bounds.csv runs.tsv views.tsv summary.tsv differences.tsv calibration.tsv Repair.lean check_lean.py README.md",
    "cross": "cross.py audit.py recurrence.py cases.tsv lengths.tsv inputs.tsv summary.json design.md README.md recurrence.md",
    "historical": "certificate.py README.md",
    "formal": "Contracts.lean Minimum.lean check.py",
}
OTHER = """
paper4/sensitivity.py paper4/sensitivity.csv paper4/article/figures.py paper4/inputs.tsv paper4/design.md paper4/budget.py paper4/budget.csv paper4/witness.py paper4/witness.csv
research-audit/course/cases.tsv research-audit/course/both.tsv
research-audit/course/check.py research-audit/course/zeros.py
source_case/palindrome.py
comparison/compare.py examples/slide225.json
observables/check.py rodger/check.py
replication/programs.py replication/study_external.py external_suite/__init__.py independent/programs.py
tools/machine.py tools/study.py tools/build.py proof/cost.py
proof/Simulation.lean proof/Blocks.lean proof/cost_general/Cost.lean
""".split()
ALLOW = {".go", ".py", ".csv", ".tsv", ".lean", ".md", ".json"}
DENY = re.compile(rb"(?i)([a-z]:\\users\\|/users/|/home/|@[a-z0-9.-]+\.[a-z]{2,}|gh[opsu]_[a-z0-9]{20}|classroom\.google\.com/)")


def contents():
    data = {}
    def add(name, raw):
        path = Path(name)
        assert path.suffix in ALLOW and not path.is_absolute() and ".." not in path.parts
        assert name not in data and not DENY.search(raw) and b"\0" not in raw, name
        raw.decode("utf8")
        data[name] = raw.replace(b"\r\n", b"\n")

    files = set(OTHER)
    for folder, names in STUDY.items():
        root = ROOT / "paper4" / folder
        files.update("paper4/"+folder+"/"+x for x in names.split())
        # A source can be finalized between study runs. Never add compiler outputs.
        for p in root.iterdir():
            if p.is_file() and p.suffix in ALLOW and not p.name.startswith("."):
                files.add(p.relative_to(ROOT).as_posix())
    for name in sorted(files):
        p = ROOT / name
        assert ROOT in p.resolve().parents and not p.is_symlink()
        add(name, p.read_bytes())

    # Keep only the two classroom programs in the pre-existing comparison controls.
    for name, column in (("comparison/results/paired.tsv", 1), ("rodger/results/cases.tsv", 1)):
        header, *lines = (ROOT/name).read_text(encoding="utf8").splitlines()
        keep = [s for s in lines if s.split("\t")[column].split("_")[0] in ("slide","exact")]
        assert len(keep) == 574
        add(name, ("\n".join([header, *keep])+"\n").encode())
    # Transducer loader reads only these seven checksums at import time.
    hashes = re.findall(r"^[a-f0-9]{64}  .+$", (ROOT/"independent/plan.md").read_text(encoding="utf8"), re.M)
    assert len(hashes) == 7
    add("independent/plan.md", ("\n".join(hashes)+"\n").encode())
    # The guide moves from paper4/archive to the root of the extracted archive.
    guide = (HERE/"README.md").read_bytes()
    add("README.md", guide.replace(b"](../tool/README.md)", b"](paper4/tool/README.md)"))
    add("verify.py", (HERE/"verify.py").read_bytes())
    data["SHA256SUMS"] = "".join(sha256(data[k]).hexdigest()+"  "+k+"\n" for k in sorted(data)).encode()
    return data


def assemble(path, data):
    with ZipFile(path, "w") as archive:
        for name, content in sorted(data.items()):
            entry = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, content, compress_type=ZIP_DEFLATED, compresslevel=9)


def main():
    if not __debug__:
        raise SystemExit("Keep assertions enabled.")
    data = contents()
    with TemporaryDirectory() as work:
        tmp = Path(work)
        archive = tmp / DEST.name
        assemble(archive, data)
        assemble(tmp/"repeat.zip", data)
        assert archive.read_bytes() == (tmp/"repeat.zip").read_bytes()
        folder = tmp/"extracted"
        with ZipFile(archive) as z:
            assert z.testzip() is None and len(z.namelist()) == len(data)
            z.extractall(folder)
        command = [sys.executable, "-I", "-S", "-B", "verify.py"]
        subprocess.run(command, cwd=folder, check=True)
        changed = folder/"paper4/budget.csv"
        changed.write_bytes(changed.read_bytes()[:-1])
        failure = subprocess.run(command, cwd=folder, capture_output=True)
        assert failure.returncode != 0 and b"File differs from release manifest: paper4/budget.csv" in failure.stderr
        assert data == contents(), "Files changed during the build"
        DEST.write_bytes(archive.read_bytes())
    line = sha256(DEST.read_bytes()).hexdigest()+"  "+DEST.name+"\n"
    DEST.with_suffix(".zip.sha256").write_bytes(line.encode())
    print("PASS. Two equal builds, isolated verification, tamper detection.", flush=True)
    print(line, end="")


if __name__ == "__main__":
    main()
