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


def strip(snapshot, y, mark, color):
    h,data=snapshot.split(':')
    assert len(data)<=12
    for j,ch in enumerate(data):
        x=115+j*21
        c.setFillColor(color if j==mark else light)
        c.rect(x,y,19,21,stroke=0,fill=1)
        if ch=='_':
            c.setStrokeColor(white if j==mark else muted)
            c.setLineWidth(1.1)
            c.rect(x+6,y+7,7,7,stroke=1,fill=0)
        else:
            label(x+9.5,y+6,ch,16,'B',12,white if j==mark else ink,'center')
        if j==int(h):
            c.setLineWidth(1.7)
            c.setStrokeColor(ink)
            c.rect(x+0.7,y+0.7,17.6,19.6,stroke=1,fill=0)
            c.setFillColor(ink)
            p=c.beginPath()
            p.moveTo(x+4,y-6)
            p.lineTo(x+9.5,y-0.7)
            p.lineTo(x+15,y-6)
            p.close()
            c.drawPath(p,stroke=0,fill=1)


def witness():
    data=table('v3experiment/mechanism/example.tsv')
    assert {r['case'] for r in data}=={'bb3_0120'}
    rows={int(r['micro']):r for r in data}
    start(1,239)
    c.translate(0,31)
    label(0,193,'After action 1',111,'B',12)
    label(115,193,'Tape 2 after 338 steps',260,'B',12)
    label(382,193,'Separator',97,'B',12)
    for y,key,name,tag,col in [(162,'clean','Unmodified','Present',blue),
                                (130,'edited','Edited','Missing',red)]:
        label(0,y+6,name,108,'B',11,col)
        strip(rows[338][key],y,4,col)
        label(382,y+6,tag,97,'B',11,col)
    c.setStrokeColor(line)
    c.setLineWidth(.8)
    c.line(0,115,479,115)
    label(0,97,'During action 2',112,'B',12)
    label(115,97,'Same tape in both runs',259,'B',12)
    for y,t,mark,txt in [(66,485,4,'Marker'),(34,514,3,'Rewritten'),(2,626,3,'Boundary')]:
        s=rows[t]
        assert s['clean']==s['edited']
        label(0,y+6,'Step '+str(t),109,'V',11)
        strip(s['edited'],y,mark,teal)
        label(382,y+6,txt,97,'B',11,teal)
    label(0,-26,'Open squares denote blanks. The outlined cell and triangle mark the head.',480,'V',10,muted)
    c.showPage()
    c.save()


if __name__=='__main__':
    witness()
