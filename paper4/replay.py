"""Rerun the physical comparisons of the long article from a complete checkout."""
from argparse import ArgumentParser
from csv import DictReader
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
from urllib.request import urlopen
import sys
import subprocess
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent


def check(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise SystemExit(f'Version mismatch for {path.name}. Check revision and line endings.')


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--jar',type=Path,required=True)
    ap.add_argument('--inputs',type=Path,help='Use local copies named by inputs.tsv without network access.')
    ap.add_argument('--lean',type=Path,help='Also compile the two main Lean developments with this Lean 4.12.0 executable.')
    args=ap.parse_args()
    if not __debug__: ap.error('Enable assertions')
    jar=args.jar.resolve()
    start=time.monotonic()
    def run(script,*extra):
        print(f'Checking {script}',flush=True)
        subprocess.run([sys.executable,'-B',script,*extra],cwd=ROOT,check=True)
    with TemporaryDirectory() as d:
        raw=args.inputs.resolve() if args.inputs else Path(d)
        with (HERE/'inputs.tsv').open(encoding='utf8',newline='') as f:
            files=list(DictReader(f,delimiter='\t'))
        assert len(files)==len(set(x['filename'] for x in files))==13
        for row in files:
            name=row['filename']
            assert Path(name).name==name
            model=jar if name=='JFLAP7.1.jar' else raw/name
            if not args.inputs and model!=jar:
                assert row['source'].startswith('https://raw.githubusercontent.com/')
                with urlopen(row['source'],timeout=50) as r:
                    data=r.read(2000000)
                model.write_bytes(data)
            check(model,row['sha256'])
        print('13 inputs verified.',flush=True)
        run('research-audit/course/check.py','--jar',jar,'--original',raw/'original.jff')
        run('paper4/historical/certificate.py','--original',raw/'original.jff')
        run('proof/check_xml.py','--verify-report')
        run('paper4/paired/study.py','--jar',jar,'--rico',raw/'mtu-corregida.jff',
            '--cs154',raw/'main.jff','--book',raw/'ex9-universal.jff')
        run('paper4/budget.py')
        run('paper4/witness.py')
        run('paper4/paired/bounds.py')
        run('paper4/cross/cross.py','--jar',jar,'--inputs',raw)
        run('paper4/cross/recurrence.py','--source',raw/'palindrome2.txt')
        run('paper4/cross/audit.py','--legacy')
    if args.lean:
        for script in ['paper4/formal/check.py','paper4/paired/check_lean.py']:
            run(script,'--lean',args.lean.resolve())
    print('PASS. Replayed both interpreter panels, historical and source controls, and bounds.')
    print('Elapsed seconds',round(time.monotonic()-start))


if __name__=='__main__':main()
