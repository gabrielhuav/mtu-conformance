"""Build the scientific archive, then optionally the separate internal review handoff."""
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import sys
import subprocess

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
PDF='Paper-2-IST-v3.1.pdf'
REPL=HERE/'Paper-2-IST-v3.1-replication.zip'
REVIEW=HERE/'Paper-2-IST-v3.1-Fable.zip'


def add(data,files):
    for name in files:
        assert name not in data and '..' not in Path(name).parts and not Path(name).is_absolute()
        raw=(ROOT/name).read_bytes()
        data[name]=raw.replace(b'\r\n',b'\n') if name.endswith(('.md','.java','.py','.tex','.bib')) else raw


def archive(path,data):
    assert all(not x.endswith(('.jar','.class','.pyc','.db')) and '/run/' not in x for x in data)
    assert [x for x in data if x.endswith('.jff')]==['model/mtu.jff']
    assert all(b'C:\\Users\\' not in t for n,t in data.items() if not n.endswith(('.zip','.pdf')))
    manifest=''.join(sha256(data[n]).hexdigest()+'  '+n+'\n' for n in sorted(data))
    with ZipFile(path,'w') as z:
        for n in sorted(data):
            z.writestr(ZipInfo(n),data[n],compress_type=ZIP_DEFLATED)
        z.writestr(ZipInfo('SHA256SUMS'),manifest.encode())
    with TemporaryDirectory() as temp:
        with ZipFile(path) as z:
            assert z.testzip() is None
            z.extractall(temp)
        for args in (['-m','v2experiment.check'],['-m','v3experiment.outcomes.analysis'],
                     ['-m','v3experiment.mechanism.check'],['-m','v3experiment.context.check'],
                     ['-m','v3experiment.transfer.policies'],['-m','v3experiment.transfer.study'],
                     ['-m','v3experiment.transfer.extend'],
                     ['-m','unittest','v2experiment.prototype.test_study','v2experiment.unary.test_study',
                     'v3experiment.outcomes.test_analysis','v3experiment.transfer.test_panel'],['review/check.py']):
            subprocess.run([sys.executable,'-B',*args],cwd=temp,check=True,stdout=subprocess.DEVNULL)
    print(path.name,len(data),sha256(path.read_bytes()).hexdigest(),flush=True)


def main():
    with ZipFile(ROOT/'ist/Paper-2-IST-replication.zip') as z:
        data={x:z.read(x) for x in z.namelist() if not x.startswith('ist/') and x not in ['SHA256SUMS','README.md']}
        for line in z.read('SHA256SUMS').decode().splitlines():
            h,n=line.split('  ',1)
            assert sha256(z.read(n)).hexdigest()==h
    files=subprocess.check_output(['git','ls-files','v2experiment','v3experiment'],text=True,cwd=ROOT).splitlines()
    add(data,files)
    add(data,['ist-v3-1/'+n for n in ['main.tex','references.bib','build.py','figures.py','fig1.pdf','highlights.txt',PDF]])
    data['README.md']=b'''# Which mutations disappear when test oracles require decodable runs?

Internal review of a Short Communication. The [manuscript](ist-v3-1/Paper-2-IST-v3.1.pdf) is the only paper under review in this snapshot. Begin with [the experimental guide](v3experiment/README.md) for reproduction and requirements. Run the checks from this directory. The embedded historical analyses provide the comparison panels. See [the initial protocol](v2experiment/plan.md) and [the additional test](v3experiment/transfer/extension.md). No public release has been authorized.
'''
    archive(REPL,data)
    if '--handoff' in sys.argv:
        reviews=['revision/'+n+'.md' for n in ['formal','empirica','editorial']]
        add(data,['ist-v3-1/'+n for n in reviews+['RESPUESTA.md','PROMPT_FABLE.md','Paper-2-IST-v3.1-LaTeX.zip']])
        add(data,['ist-v3/lit/nota.md','ist-v3/lit/seguimiento.md','ist-v3/lit/extra.bib'])
        digest=sha256(data['ist-v3-1/'+PDF]).hexdigest().encode()
        assert all(digest in data['ist-v3-1/'+n].lower() for n in reviews)
        archive(REVIEW,data)


if __name__=='__main__':
    if not __debug__:sys.exit('Enable assertions')
    main()
