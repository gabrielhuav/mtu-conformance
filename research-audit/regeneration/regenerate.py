"""Regenerate the recorded panels from external inputs in a new working tree."""
import argparse
import csv
import hashlib
import importlib
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
RF = "research-audit/rodger"
COMMANDS = (
    "v2experiment.prototype.study", "v2experiment.unary.study",
    "v2experiment.unary.posthoc", "v2experiment.unary.physical",
    "v3experiment.mechanism.replay", "v3experiment.transfer.study",
    "v3experiment.transfer.extend", "v3experiment.context.replay",
    "v3experiment.transfer.policies",
)


def verify(path, digest, text=False):
    if not path.is_file():
        raise SystemExit(f"Missing file {path}")
    data = path.read_bytes()
    if text:
        data = data.replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != digest:
        raise SystemExit(f"SHA-256 mismatch for {path}")


def entries(filename):
    for line in (ROOT / filename).read_text(encoding="utf8").splitlines():
        digest, name = line.split("  ", 1)
        if Path(name).is_absolute() or ".." in Path(name).parts:
            raise SystemExit("Invalid manifest path")
        yield name, digest


def compare(work, probe, selection=False):
    total = 0
    for name, digest in entries("EXPECTED.sha256"):
        if name.startswith(RF) and not probe:
            continue
        if selection and not (name.startswith("architecture/") or name == "v2experiment/programs.tsv"):
            continue
        verify(work / name, digest, text=True)
        total += 1
    print(f"Verified {total} regenerated tables", flush=True)


def source_check(work):
    sys.path.insert(0, str(work))
    for module in COMMANDS:
        importlib.import_module(module)
    from tools.build import build
    from replication.coverage.check import guards
    from replication.study_external import MODEL_HASH
    from rodger.check import project
    verify(work / "model/mtu.jff", MODEL_HASH)
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        build(folder / "rebuilt.jff")
        verify(folder / "rebuilt.jff", MODEL_HASH)
        print("Prototype verified. Generated and checked", len(list(guards(folder))), "edits.", flush=True)


def setup(work, inputs, probe):
    from architecture.study import interventions
    from v3experiment.context.replay import check_control
    from v2experiment.selection import materialize
    from independent.programs import prepared
    import external_suite
    external_suite.CACHE = inputs
    rico = inputs / "mtu-corregida.jff"
    check_control(rico)
    guards = work / "architecture/results"
    guards.mkdir(parents=True, exist_ok=True)
    interventions(rico, guards)
    data, cases = materialize()
    (work / "v2experiment/programs.tsv").write_bytes(data)
    print("Primary cases", len(cases), "transducer inputs", len(list(prepared(inputs))), flush=True)
    compare(work, probe, selection=True)
    subprocess.run(["java", "-version"], check=True)
    java_files = [work / name for name, _ in entries("SHA256SUMS") if name.endswith(".java")]
    with TemporaryDirectory() as temp:
        subprocess.run(["javac", "-encoding", "UTF-8", "-cp", inputs/"JFLAP7.1.jar",
                        "-d", temp, *java_files], check=True)
    print("Java compilation passed.", flush=True)


# The two catalog files live outside the extraction. The stored study modules
# use external_suite.CACHE, so redirect that setting before entering each CLI.
CHILD = """
import os, sys, runpy
from pathlib import Path
sys.path.insert(0, os.getcwd())
import external_suite
external_suite.CACHE = Path(sys.argv[1])
sys.argv = sys.argv[2:]
if sys.argv[0].endswith('.py'):
    runpy.run_path(sys.argv[0], run_name='__main__')
else:
    runpy.run_module(sys.argv[0], run_name='__main__')
"""


def run(work, inputs, probe, jobs):
    def stage(name, *args):
        print("Running", name, flush=True)
        subprocess.run([sys.executable, "-I", "-S", "-B", "-c", CHILD, inputs, name, *args],
                       check=True, cwd=work)
    jar = ["--jar", inputs/"JFLAP7.1.jar"]
    unary = [*jar, "--rico", inputs/"mtu-corregida.jff"]
    transfer = [*unary, "--local", inputs, "--write"]
    stage(COMMANDS[0], *jar)
    for name in COMMANDS[1:5]:
        stage(name, *unary)
    stage(COMMANDS[5], *transfer)
    stage(COMMANDS[6], *transfer, "--jobs", str(jobs))
    stage(COMMANDS[7], *transfer)
    stage(COMMANDS[8])
    if probe:
        stage(RF+"/run.py", *jar, "--rf", inputs/"ex9-universal.jff", "--local", inputs, "--write")
    compare(work, probe)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, help="Directory of separately supplied original files")
    parser.add_argument("--out", type=Path, help="New directory for a full regeneration")
    parser.add_argument("--probe", action="store_true", help="Include the separate three-tape probe")
    parser.add_argument("--jobs", type=int, default=2, help="Workers for the 48-edit stage")
    parser.add_argument("--compare", type=Path, help="Check generated TSVs in an existing working tree")
    args = parser.parse_args()
    if sys.version_info[:2] != (3, 12) or not __debug__:
        parser.error("Use Python 3.12 with assertions enabled")
    if args.jobs < 1 or args.out and not args.inputs or args.compare and (args.inputs or args.out):
        parser.error("Use positive --jobs, supply --inputs for --out, and use --compare separately")
    files = list(entries("SHA256SUMS"))
    for name, digest in files:
        verify(ROOT/name, digest)
    print(f"Verified {len(files)} archived files", flush=True)
    if args.compare:
        compare(args.compare, args.probe)
        return
    if not args.inputs:
        source_check(ROOT)
        return
    inputs = args.inputs.resolve()
    with (ROOT/"INPUTS.tsv").open(encoding="utf8", newline="") as f:
        for record in csv.DictReader(f, delimiter="\t"):
            if record["stage"] != "probe" or args.probe:
                verify(inputs/record["filename"], record["sha256"])
    with TemporaryDirectory() as tmp:
        work = args.out.resolve() if args.out else Path(tmp)/"preflight"
        work.mkdir(parents=True, exist_ok=False)
        for name, digest in files:
            (work/name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT/name, work/name)
        shutil.copyfile(ROOT/"SHA256SUMS", work/"SHA256SUMS")
        source_check(work)
        setup(work, inputs, args.probe)
        if args.out:
            run(work, inputs, args.probe, args.jobs)


if __name__ == "__main__":
    main()
