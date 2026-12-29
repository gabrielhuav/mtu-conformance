"""Rebuild vector artwork from the stored experiments. Python 3.12, ReportLab 4.4.9."""
import csv
import json
from pathlib import Path
import reportlab
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor, white

OUT=Path(__file__).resolve().parent
ROOT=OUT.parent
for name,ttf in [('V','Vera.ttf'),('B','VeraBd.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(Path(reportlab.__file__).parent/'fonts'/ttf)))
ink,muted,line,light,blue,teal,ochre,violet,red=map(HexColor,
    ['#122E43','#435569','#BCCCD4','#F0F5F7','#174F98','#006961','#874200','#643790','#9C381F'])


def table(path):
    with (ROOT/path).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f,delimiter='\t'))


def start(n,h):
    global c
    c=canvas.Canvas(str(OUT/f'fig{n}.pdf'),pagesize=(480,h),invariant=1,
                    pageCompression=1,initialFontName='V')
    c.setTitle(f'Testing interpreter exits / Figure {n}')
    c.setAuthor('Research figure / deterministic build')


def label(x,y,text,w,font='V',size=11,color=ink,align='left'):
    assert pdfmetrics.stringWidth(text,font,size)<=w,(text,w)
    c.setFillColor(color)
    c.setFont(font,size)
    (c.drawString if align=='left' else c.drawCentredString)(x,y,text)


def square(x,y,symbol,different):
    c.setFillColor(ochre if different else light)
    c.rect(x,y,24,22,stroke=0,fill=1)
    label(x+12,y+6,symbol,23,'B',13,white if different else ink,'center')


def row(labeltext,y,tape,bad):
    pos,data=tape.split(':')
    label(0,y+6,labeltext,100,'B',11,red if bad else blue)
    for i,s in enumerate(data):
        square(104+i*26,y,s,i==4)
    x=104+int(pos)*26+12
    c.setStrokeColor(ink)
    c.setLineWidth(1.6)
    c.line(x-8,y-2,x+8,y-2)
    label(333,y+6,'invalid' if bad else 'valid',65,'B',11,red if bad else teal)
    label(440,y+6,str(int(bad)),20,'B',12,red if bad else teal,'center')


def witness():
    key='bb2_0001'
    base='v2experiment/unary/legacy/'
    def find(file):
        return next(r for r in table(base+file+'.tsv') if r['case']==key and
                    r.get('variant','erase_095')=='erase_095')
    pair=find('pairs')
    snap=find('invalid_exits')
    assert find('posthoc')['first_missing_separator']=='1'
    assert all(v=='1' for k,v in find('physical').items() if k not in ('case','variant'))
    observed=snap['invalid_T2']
    assert observed=='5:__00_000'
    restored=observed[:6]+'1'+observed[7:]
    start(1,164)
    label(0,150,'Action '+pair['invalid_step']+'   /   '+pair['invalid_at']+' physical transitions',320,'B',12)
    label(333,150,'Tape 2',68,'B',10,muted)
    label(440,150,'Flag',48,'B',10,muted,'center')
    row('Unmodified',113,restored,False)
    row('Edited',82,observed,True)
    label(0,62,'The underlined cell is under the head. An underscore denotes a blank.',480,'V',10,muted)
    c.setStrokeColor(line)
    c.setLineWidth(1)
    c.line(0,52,479,52)
    label(0,32,'Exit after '+pair['u_steps']+' actions   /   '+format(int(pair['micro']),',')+' physical transitions',396,'B',12)
    label(0,8,'Same control, four tapes, head positions and both counts',385,'V',11)
    label(440,8,'0 vs 1',62,'B',11,red,'center')
    c.showPage()
    c.save()


if __name__=='__main__':
    witness()
