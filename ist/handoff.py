"""Build and verify a private handoff without traversing any local course archives."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import hashlib
import re
import sys
import subprocess

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
TARGET=HERE/'Paper-2-IST-Claude.zip'
PAPER='ist/Paper-2-IST-v1.pdf'
EXPECTED='C7FB64865C56193FC9DD7C329202B5506D589C9D36151C21213D3966FF4E99D6'
REPORTS=['ist/revision/'+x+'.md' for x in ('editorial','empirica','formal')]
EXTRAS=[
    'README for IAS/PROMPT_CLAUDE.md','README for IAS/README.md',
    'ist/README.md','ist/REPLICATION.md','ist/SELECCION.md','ist/revision/README.md',
    'ist/Paper-2-IST-LaTeX.zip',PAPER,'manuscript/course-notes.md',
    'docs/procedencia.md','docs/diseno.md','docs/estudio.md',
    'literature/machines.md','literature/mutation.md','literature/references.bib',
    *REPORTS,
]


def main():
    if not __debug__:
        sys.exit('Enable assertions')
    with ZipFile(HERE/'Paper-2-IST-replication.zip') as z:
        bundle={name:z.read(name) for name in z.namelist() if name not in ('SHA256SUMS','README.md')}
    for name,data in bundle.items():
        on_disk=(ROOT/name).read_bytes()
        if not name.endswith('.pdf'):
            on_disk=on_disk.replace(b'\r\n',b'\n')
        assert data==on_disk, 'Rebuild replication package for '+name
    for name in EXTRAS:
        data=(ROOT/name).read_bytes()
        if name.endswith('.md'):
            data=data.replace(b'\r\n',b'\n')
        bundle[name]=data
    assert hashlib.sha256(bundle[PAPER]).hexdigest().upper()==EXPECTED
    for report in REPORTS:
        addendum=bundle[report].decode('utf8').split('## Adenda')[-1]
        assert EXPECTED in addendum.upper() and 'APPROVE' in addendum and 'REQUEST CHANGES' not in addendum,report
    bundle['README.md']=(
        '# Paper 2 · Private review packet\n\n'
        'Empieza con el [prompt de revisión](README%20for%20IAS/PROMPT_CLAUDE.md) y el '
        '[PDF del artículo](ist/Paper-2-IST-v1.pdf). Tras la lectura independiente, consulta el '
        '[contexto y los acuerdos](README%20for%20IAS/README.md). '
        'El código y los datos se encuentran ya extraídos. Desde la raíz ejecuta '
        '\x60python -B review/check.py\x60 para comprobar las huellas y los recuentos. '
        'Las instrucciones técnicas completas están en [REPLICATION.md](ist/REPLICATION.md).\n'
    ).encode('utf8')
    for name,data in bundle.items():
        assert b'classroom.google.com' not in data and b'C:\\Users\\' not in data,name
        assert not name.endswith(('.jar','.db','.sqlite','.jsonl','.env')), name
        assert not name.startswith(('/','\\')) and '..' not in Path(name).parts, name
    with TemporaryDirectory() as tmp:
        archive=Path(tmp)/TARGET.name
        dest=Path(tmp)/'extracted'
        checks=[]
        with ZipFile(archive,'w') as z:
            for name,data in sorted(bundle.items()):
                z.writestr(ZipInfo(name),data,compress_type=ZIP_DEFLATED)
                checks.append(hashlib.sha256(data).hexdigest()+'  '+name+'\n')
            z.writestr(ZipInfo('SHA256SUMS'),''.join(checks))
        with ZipFile(archive) as z:
            assert z.testzip() is None
            z.extractall(dest)
        for name in ['README for IAS/README.md','README.md','ist/revision/README.md']:
            md=dest/name
            for url in re.findall(r'\]\(([^)]+)\)',md.read_text(encoding='utf8')):
                if '://' not in url:
                    assert (md.parent/url.replace('%20',' ')).is_file(),url
        subprocess.run([sys.executable,'-B','review/check.py'],cwd=dest,check=True)
        TARGET.write_bytes(archive.read_bytes())
    print(len(bundle),'files and a manifest in',TARGET.name)


if __name__=='__main__':
    main()
