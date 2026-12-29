"""Post hoc sensitivity of the cutoff diagnostic to the replacement implementation."""
import sys,csv,io
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from budget import table,contributions


def compare(name,pairs):
    thresholds=sorted({n for p in pairs for n in p[-2:]})
    partial=coarse=None
    assert len(pairs)==511
    for k in thresholds:
        rows=[]
        count=s=t=0
        for target,m,u,v,x,y in pairs:
            rows.append(contributions(target,m,u if x<=k else None,v if y<=k else None))
            if max(x,y)<=k:
                count+=1
                s+=int(u!=m)-int(v!=m)
                t+=int(u!=target)-int(v!=target)
        g,h,c,d=map(sum,zip(*rows))
        assert g<=8<=h and c<=240<=d
        if partial is None and g+c>0>h-c:
            partial=dict(interpreter=name,first=k,both=count,sim_lo=g+c,sim_hi=h+d,task_lo=g-d,task_hi=h-c)
        if coarse is None and min(s,-t)>511-count:
            coarse=k
    assert partial and partial['first']<=coarse<=k and (s,t)==(248,-232)
    return dict(**partial,discard_singletons=coarse,all_complete=k)


def run():
    old=table('cases.tsv')
    with (HERE/'runs.tsv').open(encoding='utf8',newline='') as f:
        runs=list(csv.DictReader(f,delimiter='\t'))
    results=[]
    for mode in ('trace','rico','book','cs154'):
        use=[r for r in runs if r['interpreter']==mode and r['program']=='slide']
        assert set(r['word'] for r in use)==set(old)
        pairs=[]
        for r in use:
            a=old[r['word']]
            assert (r['target'],r['direct'])==(a['exact'],a['direct'])
            pairs.append((r['target'],r['direct'],a['historical'],r['verdict'],
                          int(a['historical_micro']),int(r['exit'])))
        results.append(compare(mode,pairs))
    output=io.StringIO()
    w=csv.DictWriter(output,fieldnames=results[0],lineterminator='\n')
    w.writeheader()
    w.writerows(results)
    path=HERE/'bounds.csv'
    if '--write' in sys.argv:path.write_bytes(output.getvalue().encode())
    assert path.read_bytes()==output.getvalue().encode()
    print(output.getvalue().strip())


if __name__=='__main__':
    if not __debug__:sys.exit('Use assertions.')
    run()
