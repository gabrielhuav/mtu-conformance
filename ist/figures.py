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
    c.setTitle(f'Interpreter conformance / Figure {n}')
    c.setAuthor('Research figure / deterministic build')


def rect(x,y,w,h,fill=light,border=None):
    c.setFillColor(fill)
    if border:
        c.setStrokeColor(border)
        c.setLineWidth(.9)
    c.rect(x,y,w,h,stroke=int(bool(border)),fill=1)


def label(x,y,t,s=10,color=ink,bold=False,center=False):
    f='B' if bold else 'V'
    c.setFont(f,s)
    c.setFillColor(color)
    w=pdfmetrics.stringWidth(str(t),f,s)
    left=x-w/2 if center else x
    assert left>=0 and left+w<=480 and y>=0, (x,y,t,w)
    c.drawString(left,y,str(t))


def point(x,y,color):
    c.setFillColor(color)
    p=c.beginPath()
    p.moveTo(x-4,y+6)
    p.lineTo(x+4,y+6)
    p.lineTo(x,y)
    p.close()
    c.drawPath(p,stroke=0,fill=1)


def tapes():
    frames=[r for r in table('results/baseline.tsv') if r['id']=='slide_0101']
    assert len(frames)==3
    f=frames[1]
    assert [int(t['micro']) for t in frames]==[17,49,90]
    data=dict(pair.split(':') for pair in f['data'].split(','))
    machine=json.loads((ROOT/'examples/slide225.json').read_text())
    assert machine['rules']==[['q1','0','0','R','q2'],['q2','0','0','R','q2'],['q2','1','1','R','q3']]
    assert f['state']=='01' and f['trace']=='R' and f['head']=='1'
    start(1,263)
    for i,(num,name,tone,values,head,note) in enumerate([
        ('T1','Program',blue,'r00c00R01N',0,'First record of three'),
        ('T2','Data',teal,[data.get(str(j),'') for j in range(-1,6)],2,'Read 1 at position 1'),
        ('T3','State',ochre,list(f['state'])+[''],0,'01 encodes q2'),
        ('T4','Moves',violet,[f['trace'],'',''],1,'Append after R')]):
        y=213-i*46
        rect(3,y,32,26,tone)
        label(19,y+8,num,11,white,True,True)
        label(43,y+8,name,11,ink,True)
        for j,v in enumerate(values):
            x=110+j*20
            active=j==head
            rect(x,y,20,26,tone if active else white,tone if active else line)
            col=white if active else ink
            if v:
                label(x+10,y+8,v,12,col,True,True)
            else:
                rect(x+6,y+9,8,8,tone if active else white,col)
            if active:
                point(x+10,y+28,tone)
        label(323,y+9,note,10.5,ink)
    rect(3,0,474,57,light)
    for i,(step,info) in enumerate([('Load','q1  /  17'),('Rule 1','q2  /  49'),('Rule 2','q3  /  90')]):
        x=81+158*i
        if i==1:
            rect(x-79,0,158,57,ink)
        col=white if i==1 else ink
        label(x,35,step,10.5,col,True,True)
        label(x,13,info,12,col,False,True)
    c.save()


def recovery():
    frames=table('results/recovery.tsv')
    assert len(frames)==6
    start(2,160)
    for j,(stage,trace) in enumerate([('Load','No moves'),('Rule 1','S'),('Rule 2','SS')]):
        x=158+126*j
        label(x,145,stage,11,ink,True,True)
        label(x,128,trace,10,muted,False,True)
        for i,(source,name) in enumerate([('direct','Reference'),('mutant','Variant')]):
            f=frames[j+i*3]
            assert f['source']==source and int(f['step'])==j and f['head']=='0'
            assert f['trace']=='S'*j and f['state']==format(j,'02b')
            y=84-i*39
            if j==0:
                label(2,y+9,name,11,ink,True)
            if j<2:
                rect(x+15,y+13,96,1.5,line)
            col=(red if i else blue) if j==1 else teal
            rect(x-16,y,32,29,col)
            label(x,y+9,f['data'].split(':')[1],13,white,True,True)
        label(x,17,['Same value','Different write','Same value'][j],10.5,
              red if j==1 else ink,True,True)
    c.save()


def gain():
    start(3,167)
    for x,t in [(184,'At initialization'),(379,'At an interior step')]:
        label(x,149,t,11,ink,True,True)
    for i,(key,path,name) in enumerate([
        ('catalog','replication/results/pairs.tsv','Catalog'),
        ('tasks32','independent/results/pairs32.tsv','Transducers'),
        ('unary','architecture/results/pairs.tsv','Unary')]):
        extra=[r for r in table(path) if r['all']=='1' and r['terminal']=='0']
        a=sum(int(r['first'])==0 for r in extra)
        b=len(extra)-a
        audit=json.loads((ROOT/'manuscript/audit.json').read_text())[key]
        assert (a,b)==(audit['gain_initial'],audit['gain_interior'])
        y=107-43*i
        label(2,y+5,name,10.5,ink,True)
        for x,n,col in [(96,a,blue),(290,b,ochre)]:
            rect(x,y,144,19,light)
            if n:
                rect(x,y,12*n,19,col)
            label(x+151,y+5,n,11,ink,True)
    c.save()


def costs():
    data=table('replication/order.tsv')
    hits=sum(int(x['hits']) for x in data)
    assert hits==31 and len(data)==18
    start(4,173)
    for j,t in enumerate(['Record 7','Record 8','Record 9','Saving per hit']):
        label([147,228,309,419][j],152,t,10.5,ink,True,True)
    for i,(name,key,letters) in enumerate([('Adapter','normalized_gap','01B'),('Published','source_gap','10B')]):
        y=94-51*i
        label(2,y+11,name,11,ink,True)
        for j,sym in enumerate(letters):
            x=147+81*j
            col={'0':teal,'1':light,'B':blue}[sym]
            rect(x-36,y,72,36,col)
            co=ink if sym=='1' else white
            label(x,y+21,'read '+sym,10,co,False,True)
            label(x,y+6,{'0':'earlier','1':'skip','B':'baseline'}[sym],9,co,True,True)
        gap=sum(int(x[key]) for x in data)
        assert gap==hits*(2-letters.index('0'))*28
        label(419,y+11,str(gap//hits),14,ochre,True,True)
    label(240,10,'Same action in both orders: write 1, move left, enter state 4.',11,ink,True,True)
    c.save()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for figure in (tapes,recovery,gain,costs):
        figure()
