"""Compile the abstract cost model and the course application in isolation."""
import argparse
import os
from pathlib import Path
from shutil import copyfile, which
from subprocess import run
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--lean", default="lean")
args = p.parse_args()
lean = which(args.lean)
if not lean:
    p.error("Pass a Lean 4.12.0 executable via --lean.")
run([lean,"--version"],check=True)
with TemporaryDirectory() as work:
    tmp = Path(work)
    copyfile(ROOT/"proof/cost_general/Cost.lean",tmp/"Cost.lean")
    copyfile(HERE/"Repair.lean",tmp/"Repair.lean")
    run([lean,"-o","Cost.olean","Cost.lean"],cwd=tmp,check=True)
    run([lean,"Repair.lean"],cwd=tmp,env=dict(os.environ,LEAN_PATH=str(tmp)),check=True)
