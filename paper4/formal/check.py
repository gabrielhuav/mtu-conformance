"""Check the Lean files and independently compare the 147 empirical thresholds."""
from argparse import ArgumentParser
import csv
import io
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def compare(text):
    with (HERE.parent / "budget.csv").open(encoding="utf-8", newline="") as stream:
        observed = list(csv.DictReader(stream))
    computed = list(csv.DictReader(io.StringIO(text), delimiter="\t"))
    if not (len(computed) == len(observed) == len(set(r["cap"] for r in observed)) == 147):
        raise ValueError("Expected the full set of 147 distinct thresholds")
    columns = {"budget": "cap", "gLo": "Glo", "gHi": "Ghi", "cLo": "Clo", "cHi": "Chi",
               "simLo": "sim_lo", "simHi": "sim_hi", "taskLo": "task_lo", "taskHi": "task_hi"}
    for row, expected in zip(computed, observed, strict=True):
        for lean, python in columns.items():
            if int(row[lean]) != int(expected[python]):
                raise ValueError(f"Different {lean} at cap {expected['cap']}")
        both = expected["weak"]
        if both not in {"all", "some", "none"}:
            raise ValueError(f"Unrecognized classification {both}")
        tradeoff = int(expected["sim_lo"]) > 0 and int(expected["task_hi"]) < 0
        if (int(row["all"]), int(row["some"]), int(row["tradeoff"])) != (
            int(both == "all"), int(both != "none"), int(tradeoff)
        ):
            raise ValueError(f"Classification mismatch at cap {expected['cap']}")
    first = next(row["budget"] for row in computed if row["tradeoff"] == "1")
    print(f"{len(computed)} thresholds agree. First forced tradeoff at {first}.")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean", help="Lean executable, tested with Lean 4.12.0")
    args = parser.parse_args()
    lean = shutil.which(args.lean)
    if not lean:
        parser.error("Lean was not found. Specify its path with --lean.")
    lean = Path(lean).absolute()
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        env = dict(os.environ, LEAN_PATH=temp)

        def run(*params, cwd=folder):
            result = subprocess.run([lean, *params], cwd=cwd, env=env, capture_output=True,
                                    encoding="utf-8", errors="replace")
            if result.returncode or "warning:" in result.stdout or result.stderr.strip():
                raise RuntimeError(result.stdout + result.stderr)
            return result.stdout

        for name in ["Contracts.lean", "Minimum.lean"]:
            shutil.copyfile(HERE/name, folder/name)
        print(run("--version").strip())
        run("-o", "Contracts.olean", "Contracts.lean")
        data = run("--run", HERE/"Contracts.lean", cwd=ROOT)
        printout = run("Minimum.lean")
        checked = re.findall(r"'MTU.Contracts\.(\w+)' depends on axioms: \[([^\]]*)\]", printout)
        if len(checked) != 13 or "minimumDisclosure" not in dict(checked):
            raise ValueError(printout)
        for theorem, axioms in checked:
            if set(axioms.split(", ")) - {"propext", "Classical.choice", "Quot.sound"}:
                raise ValueError(f"Unexpected dependency in {theorem}: {axioms}")
        print(f"{len(checked)} declarations checked against the standard axiom list.")
        compare(data)


if __name__ == "__main__":
    main()
