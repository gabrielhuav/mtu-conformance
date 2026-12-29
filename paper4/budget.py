"""Reconstruct the two-contract audit. CPython 3.12, no external modules."""
import argparse
from collections import Counter
import csv
import io
from itertools import product
from pathlib import Path

HERE=Path(__file__).resolve().parent
COURSE=HERE.parent/'research-audit/course'


def table(name):
    with (COURSE/name).open(encoding='utf8',newline='') as f:
        obs=list(csv.DictReader(f,delimiter='\t'))
    out={r['word']:r for r in obs}
    assert len(out)==len(obs)==511
    return out


def contributions(t,m,u,v):
    def limits(y):
        return (int(y!=m),)*2 if y is not None else (0,1)
    a,b=limits(u)
    c,d=limits(v)
    return (a-d,b-c,0,0) if t==m else (0,0,a-d,b-c)


def classify(g,h,c,d,k):
    # g=G lower, h=G upper, c=C lower, d=C upper
    if min(g+c,g-d)>=k:return 'all'
    if min(h,h-c,h+d)>=k:return 'some'
    return 'none'


def test():
    # All interval pairs with each endpoint between -5 and +5.
    checked=0
    for g,h,c,d in product(range(-5,6),repeat=4):
        if g>h or c>d:continue
        scores=[min(x+y,x-y) for x in range(g,h+1) for y in range(c,d+1)]
        for k in (0,1):
            assert classify(g,h,c,d,k)==('all' if min(scores)>=k else 'none' if max(scores)<k else 'some')
            checked+=1
    assert checked==8712
    for t,m,u,v in product('AR','AR',('A','R',None),('A','R',None)):
        gl,gh,cl,ch=contributions(t,m,u,v)
        observed={(int(x!=m)-int(y!=m),int(x!=t)-int(y!=t)) for x,y in product(u or 'AR',v or 'AR')}
        assert observed=={(g+c,g-c) for g in range(gl,gh+1) for c in range(cl,ch+1)}


def recompute():
    old,new=table('cases.tsv'),table('both.tsv')
    words={''.join(x) or 'lambda' for m in range(9) for x in product('01',repeat=m)}
    assert words==set(old)==set(new)
    pairs=[]
    for w,r in old.items():
        s=new[w]
        t,m,u,v=r['exact'],r['direct'],r['historical'],s['slide_prototype']
        assert (t,m)==(s['target'],s['slide_direct']) and u in 'AR' and v in 'AR'
        pairs.append((t,m,u,v,int(r['historical_micro']),int(s['slide_micro'])))
    changes={n for p in pairs for n in p[-2:]}
    powers={2**i for i in range((max(changes)-1).bit_length()+1)}
    results=[]
    for cap in sorted(changes|powers):
        statuses=Counter()
        vals=[]
        cc_s=cc_t=0
        for t,m,a,b,ua,vb in pairs:
            u=a if ua<=cap else None
            v=b if vb<=cap else None
            vals.append(contributions(t,m,u,v))
            statuses[(bool(u),bool(v))]+=1
            if u and v:
                cc_s+=int(u!=m)-int(v!=m)
                cc_t+=int(u!=t)-int(v!=t)
        gl,gh,cl,ch=map(sum,zip(*vals))
        both=statuses[True,True]
        results.append(dict(cap=cap,power=int(cap in powers),both=both,old_only=statuses[True,False],
                   new_only=statuses[False,True],neither=statuses[False,False],
                   cc_sim=cc_s if both else 'NA',cc_task=cc_t if both else 'NA',
                   Glo=gl,Ghi=gh,Clo=cl,Chi=ch,sim_lo=gl+cl,sim_hi=gh+ch,
                   task_lo=gl-ch,task_hi=gh-cl,weak=classify(gl,gh,cl,ch,0),
                   strict=classify(gl,gh,cl,ch,1)))
        assert gl<=8<=gh and cl<=240<=ch
        assert gl+cl<=248<=gh+ch and gl-ch<=-232<=gh-cl
    for a,b in zip(results,results[1:]):
        assert all(a[k]<=b[k] for k in ('Glo','Clo','both','sim_lo','task_lo'))
        assert all(a[k]>=b[k] for k in ('Ghi','Chi','neither','sim_hi','task_hi'))
    assert (results[-1]['both'],results[-1]['cc_sim'],results[-1]['cc_task'])==(511,248,-232)
    return results


def main():
    if not __debug__:raise RuntimeError('Enable assertions.')
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    test()
    rows=recompute()
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    dest=HERE/'budget.csv'
    if args.write:dest.write_bytes(s.getvalue().encode())
    assert dest.read_bytes()==s.getvalue().encode()
    print(len(rows),'limits. First bound with forced signs',next(x['cap'] for x in rows if x['sim_lo']>0 and x['task_hi']<0))
    for key in ('weak','strict'):
        print('First impossible joint improvement',key,next(x['cap'] for x in rows if x[key]=='none'))


if __name__=='__main__':main()
