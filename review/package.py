"""Assemble and verify a private review snapshot using an explicit file list."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'review' / 'paper-2-review.zip'
FILES = [
    'review/REVIEW.txt', 'review/check.py', 'manuscript/paper-2-anonymous.pdf',
    'manuscript/highlights.txt', 'manuscript/audit.py', 'manuscript/audit.json',
    'simulator/MTU.html', 'model/mtu.jff', 'examples/slide225.json',
    'proof/Simulation.lean', 'proof/Blocks.lean', 'proof/cost_general/Cost.lean',
    'rodger/results/cases.tsv', 'rodger/results/views.tsv',
    'replication/results/pairs.tsv', 'replication/results/witnesses.tsv',
    'replication/coverage/coverage.tsv', 'replication/order.tsv',
    'independent/results/pairs32.tsv', 'independent/results/pairs64.tsv',
    'independent/results/witnesses32.tsv', 'independent/results/witnesses64.tsv',
    'architecture/results/pairs.tsv', 'architecture/results/witnesses.tsv',
    'cost_trials/results/trials.tsv', 'cost_trials/results/views.tsv',
    'source_case/results/cases.tsv', 'observation_cost/measure.py',
    'observation_cost/results/summary.json',
    *['observation_cost/results/times%d.tsv'%n for n in range(1,6)]
]


def assemble():
    if not __debug__:
        raise RuntimeError("Enable Python assertions.")
    manifest = []
    with tempfile.TemporaryDirectory() as temp:
        tmp = Path(temp)
        arc = tmp/'snapshot.zip'
        with zipfile.ZipFile(arc, 'w') as z:
            for f in FILES:
                data = (ROOT/f).read_bytes()
                if not f.endswith('.pdf'):
                    data = data.replace(b'\r\n',b'\n')
                    for forbidden in (b'gabrielhuav',b'hurtado',b'classroom.google',b'c:\\users\\'):
                        assert forbidden not in data.lower(), f
                manifest.append(sha256(data).hexdigest()+'  '+f+'\n')
                z.writestr(zipfile.ZipInfo(f), data, compress_type=zipfile.ZIP_DEFLATED)
            z.writestr(zipfile.ZipInfo('SHA256SUMS'), ''.join(manifest))
        with zipfile.ZipFile(arc) as z:
            assert z.testzip() is None
            z.extractall(tmp/'extracted')
        subprocess.run([sys.executable,'-B','review/check.py'], cwd=tmp/'extracted', check=True)
        TARGET.write_bytes(arc.read_bytes())
        print(len(FILES), "verified files and a manifest in", TARGET.name)


if __name__ == '__main__':
    assemble()
