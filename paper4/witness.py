"""Select a minimum set of observed verdict cells which forces S >= 1 and H <= -1."""
from pathlib import Path
import csv
from itertools import combinations, product
import io, sys
from budget import table, contributions, recompute

HERE=Path(__file__).resolve().parent
LABELS=('shared','sim','task','neither')


def extract(old,new,cap,words):
    buckets={k:[] for k in LABELS}
    need=len(words)+1
    for word in words:
        x,y=old[word],new[word]
        m,t=x['direct'],x['exact']
        for side,value,cost in [('old',x['historical'],int(x['historical_micro'])),
                                ('new',y['slide_prototype'],int(y['slide_micro']))]:
            if cost>cap:continue
            # Old mismatch or new match supports simulation gain.
            s=(value!=m)==(side=='old')
            # Old match or new mismatch supports task loss.
            h=(value==t)==(side=='old')
            label=LABELS[(not s)*2+(not h)]
            buckets[label].append(dict(word=word,side=side,verdict=value,seen_at=cost,role=label))
    common=min(len(buckets['shared']),need)
    remaining=need-common
    if min(len(buckets['sim']),len(buckets['task']))<remaining:return None
    return buckets['shared'][:common]+buckets['sim'][:remaining]+buckets['task'][:remaining]


def score(old,words,selected):
    lookup={(r['word'],r['side']):r['verdict'] for r in selected}
    assert len(lookup)==len(selected)
    g,h,c,d=map(sum,zip(*(contributions(old[w]['exact'],old[w]['direct'],
                                lookup.get((w,'old')),lookup.get((w,'new'))) for w in words)))
    return min(g+c,c-h)


def certify():
    rows=recompute()
    old=table('cases.tsv')
    new=table('both.tsv')
    words=sorted(old,key=lambda x:(0 if x=='lambda' else len(x),x))
    parent=next(r['cap'] for r in rows if r['sim_lo']>0 and r['task_hi']<0)
    coarse=next(r['cap'] for r in rows if r['both'] and
                  min(r['cc_sim'],-r['cc_task'])>len(words)-r['both'])
    assert parent==452 and coarse==551
    result=[]
    for r in rows:
        selected=extract(old,new,r['cap'],words)
        assert bool(selected)==(r['sim_lo']>0 and r['task_hi']<0)
        if not selected or r['cap'] not in (parent,1305):continue
        assert score(old,words,selected)==1
        assert len(selected)=={452:770,1305:544}[r['cap']]
        # Remove every retained verdict once and re-evaluate under unrestricted completions.
        assert all(score(old,words,selected[:i]+selected[i+1:])<1 for i in range(len(selected)))
        result.extend(dict(cap=r['cap'],**v) for v in selected)
    assert len(result)==1314
    return result


def brute():
    # Exhaust all labeled domains of size 1..3 with the task fixed to A (label symmetry).
    for n in (1,2,3):
        words=list(range(n))
        for labels in product('AR',repeat=3*n):
            old={i:dict(direct=labels[3*i],exact='A',historical=labels[3*i+1],historical_micro=1) for i in words}
            new={i:dict(slide_prototype=labels[3*i+2],slide_micro=1) for i in words}
            cells=[dict(word=w,side=side,verdict=labels[3*w+j]) for w in words for j,side in [(1,'old'),(2,'new')]]
            best=min((k for k in range(2*n+1) for subset in combinations(cells,k) if score(old,words,subset)>=1),default=0)
            chosen=extract(old,new,1,words)
            assert best==(len(chosen) if chosen else 0)


if __name__=='__main__':
    if not __debug__:sys.exit('Enable assertions')
    brute()
    records=certify()
    out=io.StringIO()
    w=csv.DictWriter(out,fieldnames=records[0],lineterminator='\n')
    w.writeheader()
    w.writerows(records)
    p=HERE/'witness.csv'
    if '--write' in sys.argv:p.write_bytes(out.getvalue().encode())
    assert out.getvalue().encode()==p.read_bytes()
    print('PASS. 770/785 available verdict cells at cap 452 and 544/1022 at cap 1305.')
