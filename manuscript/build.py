"""Build both readings of the manuscript and the editable bundle using pdfLaTeX."""
from pathlib import Path
from tempfile import TemporaryDirectory
import re
import shutil
import subprocess
import zipfile

HERE = Path(__file__).resolve().parent
SOURCES = ['main.tex', 'study.tex', 'references.tex', 'anonymous.tex', 'highlights.txt']


def build():
    def read(file):
        return (HERE/file).read_text(encoding="utf-8")

    text = read('main.tex') + read('study.tex')
    refs = re.findall(r'\\bibitem\{([^}]+)\}', read('references.tex'))
    citations = [key for group in re.findall(r'\\cite\{([^}]+)\}', text) for key in group.split(',')]
    if len(refs) != len(set(refs)) or set(refs) != set(citations):
        raise ValueError('Check duplicate, unused or missing references')
    hl = read('highlights.txt').splitlines()
    if not 3 <= len(hl) <= 5 or not all(0 < len(item) <= 85 for item in hl):
        raise ValueError('Check the highlights')
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        builds = {'main': 'paper-2.pdf', 'anonymous': 'paper-2-anonymous.pdf'}
        for src in builds:
            for _ in range(2):
                res = subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error',
                                      '-output-directory='+str(folder), src+'.tex'],
                                     cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                if res.returncode:
                    raise RuntimeError(res.stdout.decode(errors='replace')[-1800:])
            log = (folder/(src+'.log')).read_text(encoding='utf8', errors='replace')
            issues = [s for s in log.splitlines() if 'Overfull' in s or 'undefined' in s.lower()
                      or 'LaTeX Warning:' in s or 'Rerun to get' in s]
            if issues:
                raise RuntimeError(issues)
        for src, name in builds.items():
            shutil.copyfile(folder/(src+'.pdf'), HERE/name)
            print(name)
    with zipfile.ZipFile(HERE/'paper-2-source.zip', 'w') as z:
        for source in SOURCES+['build.py']:
            entry = zipfile.ZipInfo(source)
            z.writestr(entry, read(source).encode('utf8'), compress_type=zipfile.ZIP_DEFLATED)
    print(len(refs), 'cited references,', len(hl), 'highlights')


if __name__ == '__main__':
    build()
