"""Vector illustrations from the archived observations. ReportLab 4.4.9."""
from pathlib import Path
import csv
import reportlab
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

HERE=Path(__file__).resolve().parent
DATA=HERE.parent
for name,file in [('V','Vera.ttf'),('B','VeraBd.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(Path(reportlab.__file__).parent/'fonts'/file)))
ink,mid,light,grid,blue,teal,rust,violet,white=map(HexColor,
    ['#102D40','#425969','#F0F5F7','#BCCDD5','#175699','#006B60','#A03B14','#643591','#FFFFFF'])


def read(name):
    with (DATA/name).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f,delimiter='\t' if name.endswith('.tsv') else ','))


def start(n,h):
    global c,H
    H=h
    c=canvas.Canvas(str(HERE/f'fig{n}.pdf'),pagesize=(492,h),invariant=1)
    c.setTitle(['','Source boundaries','Evidence under censoring','Palindrome discrepancies'][n])
    c.setAuthor('Gabriel Hurtado Avilés')
    c.setLineJoin(1)


def text(x,y,s,size=11,col=ink,b=False,align=0):
    face='B' if b else 'V'
    w=pdfmetrics.stringWidth(s,face,size)
    left=x-align*w
    assert -.1<=left and left+w<=492.1 and 2<=y<H,(x,y,s,w)
    c.setFillColor(col)
    c.setFont(face,size)
    c.drawString(left,H-y,s)


def line(x,y,u,v,col=grid,w=.7,dash=None):
    c.setStrokeColor(col)
    c.setLineWidth(w)
    c.setDash(dash or [])
    c.line(x,H-y,u,H-v)
    c.setDash([])


def fill(x,y,w,h,col,edge=None):
    c.setFillColor(col)
    c.setLineWidth(1)
    if edge:c.setStrokeColor(edge)
    c.rect(x,H-y-h,w,h,fill=1,stroke=int(edge is not None))


def point(x,y,col,kind='circle'):
    c.setStrokeColor(col)
    c.setLineWidth(1.7)
    c.setFillColor(white)
    if kind=='circle':c.circle(x,H-y,3.05,fill=1,stroke=1)
    else:fill(x-3,y-3,6,6,col)


def finish():
    c.showPage()
    c.save()


def course():
    src=[r for r in read('paired/views.tsv') if r['interpreter']=='trace' and r['word']=='0101']
    exits=[r for r in read('paired/runs.tsv') if r['interpreter']=='trace' and r['word']=='0101']
    assert len(src)==6 and len(exits)==2
    start(1,232)
    for x,t in [(2,'Source'),(123,'Actions'),(201,'State'),(307,'Work tape'),(449,'Transitions')]:
        text(x,15,t,11,mid,True,0 if x==2 else .5)
    line(0,23,492,23)
    for i,r in enumerate(src):
        j=int(r['step'])
        y=43+27*i+7*(i//3)
        if j==0:
            text(2,y+2,'Original' if i==0 else 'Blank test',11.8,ink,True)
        if j==2:fill(93,y-15,396,24,light)
        text(123,y+2,str(j),12,ink,False,.5)
        text(201,y+2,r['state'],12,violet,True,.5)
        for k,cell in enumerate(r['data'].split(',')):
            idx,val=cell.split(':')
            assert int(idx)==k
            active=k==int(r['head'])
            x=259+24*k
            fill(x,y-14,22,22,blue if active else white,blue if active else grid)
            text(x+11,y+1,val,12,white if active else ink,active,.5)
            if active:line(x+2,y+11,x+20,y+11,blue,1.65)
        text(448,y+2,r['micro'],12,ink,False,.5)
    line(0,115,492,115)
    line(0,204,492,204)
    for i,r in enumerate(exits):
        x=2 if i==0 else 220
        text(x,222,('Original accepts at ' if i==0 else 'Blank test rejects at ')+r['exit']+'.',11.8,teal if i==0 else rust,True)
    finish()


def caps():
    rows=read('budget.csv')
    start(2,260)
    # Zoom on the two changes of sign, with exact step functions.
    left,right=55,471
    x=lambda n:left+(n-340)/(640-340)*(right-left)
    y=lambda v:36+(200-v)*.348
    text(1,12,'Guaranteed margin (cases)',11.5,ink,True)
    for n in [-300,-200,-100,0,100,200]:
        line(left,y(n),right,y(n),mid if not n else grid,1.2 if not n else .65)
        text(left-8,y(n)+4,str(n),10.7,mid,False,1)
    for n in range(340,641,50):
        line(x(n),y(-300),x(n),y(-300)+4,mid)
        text(x(n),y(-300)+17,str(n),10.6,mid,False,.5)
    text((left+right)/2,249,'Physical transition limit per run',11.3,ink,True,.5)
    prior=[r for r in rows if int(r['cap'])<=340][-1]
    entries=[r for r in rows if 340<int(r['cap'])<=640]
    def val(r,i):
        if i==0:return min(int(r['sim_lo']),-int(r['task_hi']))
        return min(int(r['cc_sim']),-int(r['cc_task']))-511+int(r['both'])
    for i,col in [(1,rust),(0,teal)]:
        v=val(prior,i)
        t=340
        for r in entries:
            n=int(r['cap'])
            a=val(r,i)
            assert -300<=a<=200 and -300<=v<=200
            line(x(t),y(v),x(n),y(v),col,2,[4,2] if i else None)
            if v!=a:line(x(n),y(v),x(n),y(a),col,2)
            t,v=n,a
        line(x(t),y(v),x(640),y(v),col,2,[4,2] if i else None)
        k=next(int(r['cap']) for r in entries if val(r,i)>0)
        marker=val(next(r for r in entries if int(r['cap'])==k),i)
        point(x(k),y(marker),col,'square' if i else 'circle')
        text(x(k)-6,y(0)-8,str(k),11,col,True,1)
    line(201,9,226,9,teal,2)
    text(232,13,'Keep partial pairs',10.6,teal,True)
    line(347,9,372,9,rust,2,[4,2])
    text(378,13,'Hide both cells',10.6,rust,True)
    finish()


def palindrome():
    rows=read('cross/lengths.tsv')
    start(3,254)
    left,right=45,471
    x=lambda n:left+n*(right-left)/14
    y=lambda v:30+174*(.56-v)/.56
    fill(x(10.5),y(.56),right-x(10.5),174,light)
    for k in range(6):
        line(left,y(k/10),right,y(k/10))
        text(36,y(k/10)+4,str(k*10)+'%',10.4,mid,False,1)
    for k in range(15):
        text(x(k),221,str(k),10.7,mid,False,.5)
    text(256,243,'Word length',11.5,ink,True,.5)
    text(2,13,'Error rate',11.5,ink,True)
    text(106,13,'All words',11,blue,True)
    point(94,9,blue)
    text(207,13,'True palindromes',11,rust,True)
    point(195,9,rust,'square')
    text(x(12.25),23,'Source only',10,mid,True,.5)
    for j,col in [(0,blue),(1,rust)]:
        pts=[]
        for r in rows:
            n=int(r['length'])
            q=int(r['FN'])/(int(r['TP'])+int(r['FN'])) if j else int(r['errors'])/int(r['words'])
            pts.append((x(n),y(q)))
        for a,b in zip(pts,pts[1:]):line(*a,*b,col,1.6,[4,2] if j else None)
        for a,b in pts:point(a,b,col,'square' if j else 'circle')
    finish()


if __name__=='__main__':
    course()
    caps()
    palindrome()
