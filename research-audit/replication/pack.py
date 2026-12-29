"""Prepare and verify the data-only supplement from an explicit allowlist."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from hashlib import sha256
import re
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ARCHIVE=HERE/'MTU-3.2-recount.zip'
DATA={
    'v2experiment':'programs',
    'v2experiment/prototype/results':'baseline coverage pairs',
    'v2experiment/unary/external':'baseline clean_exits invalid_exits physical pairs',
    'v3experiment/transfer':'clean pairs extra physical comparisons snapshots',
    'v3experiment/context':'reads returns',
    'v3experiment/mechanism':'boundaries episodes example',
}


def digest(data):
    return sha256(data).hexdigest()


def expected(d):
    return ''.join(p.name+'\t'+digest(p.read_bytes())+'\n' for p in sorted(d.iterdir())).encode()


def run(data):
    data['SHA256SUMS']=''.join(digest(data[n])+'  '+n+'\n' for n in sorted(data)).encode()
    with TemporaryDirectory() as d:
        tmp=Path(d)
        zpath=tmp/'release.zip'
        with ZipFile(zpath,'w') as z:
            for name,content in sorted(data.items()):
                assert not re.search(rb'(?i)([a-z]:\\users\\|/users/|/home/|@[\w.-]+\.\w+|gh[opsu]_[a-z0-9]{20})',content),name
                z.writestr(ZipInfo(name),content,compress_type=ZIP_DEFLATED)
        dest=tmp/'check'
        with ZipFile(zpath) as z:
            assert z.testzip() is None
            z.extractall(dest)
        subprocess.run([sys.executable,'-I','-S','-B','verify.py'],cwd=dest,check=True,stdout=subprocess.DEVNULL)
        hashes=expected(dest/'output')
        if 'expected.tsv' in data:
            assert data['expected.tsv']==hashes
            subprocess.run([sys.executable,'-I','-B','figure/figures.py'],cwd=dest,check=True)
            assert (dest/'figure/fig1.pdf').read_bytes()==(ROOT/'ist-v3-1/fig1.pdf').read_bytes()
            negative=dest/'v2experiment/programs.tsv'
            negative.write_bytes(negative.read_bytes()[:-2])
            ret=subprocess.run([sys.executable,'-I','-S','-B','verify.py'],cwd=dest,capture_output=True)
            assert ret.returncode and b'Changed input v2experiment/programs.tsv' in ret.stderr
            ARCHIVE.write_bytes(zpath.read_bytes())
            print(ARCHIVE.name,len(data),digest(ARCHIVE.read_bytes()))
    del data['SHA256SUMS']
    return hashes


def main():
    if not __debug__:sys.exit('Enable assertions.')
    dataset={f'{folder}/{n}.tsv' for folder,names in DATA.items() for n in names.split()}
    assert len(dataset)==20
    book=['controls.tsv','matched.tsv','pairs.tsv','violations.tsv','summary.json','run.py','plan.md','README.md']
    files={n:ROOT/n for n in dataset|{'research-audit/rodger/'+x for x in book}}
    files.update({n:HERE/n for n in ['recount.py','reproduction.md','verify.py','README.md','match.py']})
    files.update({'figure/figures.py':ROOT/'ist-v3-1/figures.py','scope.py':HERE.parent/'scope/scope.py'})
    data={n:p.read_bytes().replace(b'\r\n',b'\n') for n,p in files.items()}
    data['expected.tsv']=run(data)
    run(data)


if __name__=='__main__':
    main()
