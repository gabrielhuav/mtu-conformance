"""Run inside the extracted recount archive. No network, JAR or external data."""
from hashlib import sha256
from pathlib import Path
import sys
import subprocess
import shutil
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parent


def check_manifest():
    lines=(ROOT/'SHA256SUMS').read_text(encoding='utf8').splitlines()
    hashes={}
    for line in lines:
        digest,name=line.split('  ',1)
        assert name not in hashes and ROOT in (ROOT/name).resolve().parents
        hashes[name]=digest
    for name,digest in hashes.items():
        if sha256((ROOT/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('Changed input '+name)
    print('Verified',len(hashes),'files.',flush=True)


def run():
    if not __debug__:
        sys.exit('Run without -O.')
    check_manifest()
    out=ROOT/'output'
    out.mkdir(exist_ok=False)
    sys.path.insert(0,str(ROOT))
    from match import compare
    def invoke(*args):
        subprocess.run([sys.executable,'-I','-S','-B',*args],check=True,cwd=ROOT)
    invoke('recount.py','.', '--out', out)
    compare(ROOT,out)
    with TemporaryDirectory() as d:
        src=Path(d)/'scope.py'
        shutil.copyfile(ROOT/'scope.py',src)
        invoke(src,ROOT)
        for name in ['sensitivity','edits','tasks','combinations']:
            shutil.copyfile(src.with_name(name+'.csv'),out/(name+'.csv'))
    invoke('research-audit/rodger/run.py')
    actual={p.name:sha256(p.read_bytes()).hexdigest() for p in out.iterdir()}
    assert len(actual)==9
    if (ROOT/'expected.tsv').is_file():
        expected=dict(line.split('\t') for line in (ROOT/'expected.tsv').read_text().splitlines())
        if actual!=expected:
            sys.exit('Output digest mismatch. Compare files against expected.tsv.')
        print('PASS. Nine output files agree byte for byte.')
    else:
        print('Generation run. No expected digest file yet.')


if __name__=='__main__':
    run()
