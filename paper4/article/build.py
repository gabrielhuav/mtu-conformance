"""Compile the flat Elsevier package in a clean directory. Requires Python 3.12 and TeX."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import os
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SOURCES = ['main.tex', 'references.bib', *[f'fig{i}.pdf' for i in range(1,4)]]
PDF = 'Paper-2-IST-v4.0.pdf'
ZIP = 'Paper-2-IST-v4.0-LaTeX.zip'


def compile_paper():
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    if '--regenerate' in sys.argv:
        subprocess.run([sys.executable,'-B',str(HERE/'figures.py')], check=True)
    tex=(HERE/'main.tex').read_text(encoding='utf8')
    bib=(HERE/'references.bib').read_text(encoding='utf8')
    hl=(HERE/'highlights.txt').read_text(encoding='utf8').splitlines()
    assert 3<=len(hl)<=5 and all(1<=len(x)<=85 for x in hl)
    abstract=tex.split(r'\begin{abstract}')[1].split(r'\end{abstract}')[0]
    assert len(abstract.split())<=300
    assert re.findall(r'\\lead\{(.*?)\}',abstract)==['Context','Objectives','Methods','Results','Conclusion']
    assert 1<=tex.split(r'\begin{keyword}')[1].split(r'\end{keyword}')[0].count(r'\sep')+1<=7
    refs=re.findall(r'@\w+\{(.*?),',bib)
    cited={x for group in re.findall(r'\\cite(?:\[.*?\])?\{(.*?)\}',tex) for x in group.split(',')}
    assert len(set(refs))==len(refs) and set(refs)==cited, (set(refs)-cited,cited-set(refs))
    captions=re.findall(r'\\caption\{(.+?)\}\\label\{fig:\w+\}',tex)
    assert len(captions)==tex.count(r'\begin{figure}')==3 and all('Codex' in c for c in captions)
    assert tex.count(r'\begin{table}')==6
    assert len(re.findall(r'\\label\{(.*?)\}',tex)) == len(set(re.findall(r'\\label\{(.*?)\}',tex)))
    env=dict(os.environ,SOURCE_DATE_EPOCH='1798502400',FORCE_SOURCE_DATE='1')
    with TemporaryDirectory() as temp:
        tmp=Path(temp)
        for src in SOURCES:
            shutil.copyfile(HERE/src,tmp/src)
        for i in range(3):
            for cmd in ([['pdflatex','-interaction=nonstopmode','-halt-on-error','main.tex']]
                        +([['bibtex','main']] if i==0 else [])):
                p=subprocess.run(cmd,cwd=tmp,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
                if p.returncode:
                    raise RuntimeError(p.stdout.decode(errors='replace')[-1700:])
        def read(ext):
            return (tmp/('main.'+ext)).read_text(encoding='utf8',errors='replace')
        bad=[s for s in (read('log')+read('blg')).splitlines() if any(k in s for k in
            ('Overfull','LaTeX Warning','undefined references','Warning--','Package natbib Warning','Package hyperref Warning','Rerun to get'))]
        if bad:
            raise RuntimeError(bad)
        assert len(re.findall(r'\\bibitem',read('bbl')))==len(refs)
        with ZipFile(tmp/ZIP,'w') as bundle:
            for name in SOURCES+['main.bbl']:
                data=(tmp/name).read_bytes()
                if not name.endswith('.pdf'):
                    data=data.replace(b'\r\n',b'\n')
                bundle.writestr(ZipInfo(name),data,compress_type=ZIP_DEFLATED)
        shutil.copyfile(tmp/'main.pdf',HERE/PDF)
        shutil.copyfile(tmp/ZIP,HERE/ZIP)
        print('Abstract words:',len(abstract.split()),'References:',len(refs))
        print([s for s in read('log').splitlines() if 'Output written' in s])


if __name__=='__main__':
    compile_paper()
