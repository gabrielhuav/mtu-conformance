"""Package the frozen scientific core and verify extraction in isolation."""
from pathlib import Path
import hashlib
import subprocess
import sys
import tempfile
import zipfile

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'ist'
TARGET=HERE/'Paper-2-IST-replication.zip'
PARTS={'alphabet','architecture','comparison','cost_trials','examples','external_suite',
       'independent','model','observables','observation_cost','proof','replication',
       'results','rodger','simulator','source_case','tools'}
EXTRA=['manuscript/audit.py','manuscript/audit.json','review/check.py','ist/build.py',
       'ist/figures.py','ist/main.tex','ist/references.bib','ist/highlights.txt',
       *[f'ist/fig{i}.pdf' for i in range(1,5)]]


def main():
    if not __debug__:
        sys.exit('Enable assertions')
    names=subprocess.check_output(['git','ls-files'],cwd=ROOT,text=True).splitlines()
    files=sorted([x for x in names if x.split('/')[0] in PARTS]+EXTRA)
    assert len(set(files))==len(files)
    assert [p for p in files if p.endswith('.jff')]==['model/mtu.jff']
    assert not any(p.endswith(('.jar','.class','.zip')) for p in files)
    files.append('ist/REPLICATION.md')
    with tempfile.TemporaryDirectory() as tmp:
        archive=Path(tmp)/TARGET.name
        hashes=[]
        with zipfile.ZipFile(archive,'w') as z:
            for f in files:
                data=(ROOT/f).read_bytes()
                if not f.endswith('.pdf'):
                    data=data.replace(b'\r\n',b'\n')
                    assert b'classroom.google.com' not in data and b'C:\\Users\\' not in data,f
                if f=='ist/REPLICATION.md':
                    f='README.md'
                z.writestr(zipfile.ZipInfo(f),data,compress_type=zipfile.ZIP_DEFLATED)
                hashes.append(hashlib.sha256(data).hexdigest()+'  '+f+'\n')
            z.writestr(zipfile.ZipInfo('SHA256SUMS'),''.join(hashes))
        dest=Path(tmp)/'review'
        with zipfile.ZipFile(archive) as z:
            assert z.testzip() is None
            z.extractall(dest)
        for cmd in [['review/check.py'],['proof/check_xml.py'],['proof/cost.py'],
                    ['simulator/build.py','--check'],['simulator/portable.py','--check']]:
            subprocess.run([sys.executable,'-B',*cmd],cwd=dest,check=True)
        subprocess.run(['node','simulator/test.cjs'],cwd=dest,check=True)
        TARGET.write_bytes(archive.read_bytes())
        print('Checked',len(files),'files plus manifest')


if __name__=='__main__':
    main()
