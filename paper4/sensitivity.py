"""Post-review checks. Distinguish preserving partial observations from joint feasibility."""
from pathlib import Path
import csv
import sys
import io
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE/'tool'))
from budget import recompute, table
from audit import evaluate


def analyse():
    results=[]
    for r in recompute():
        for direction in ('forward','rollback'):
            gl,gh,cl,ch=(r[f] for f in ('Glo','Ghi','Clo','Chi'))
            if direction=='rollback':
                gl,gh,cl,ch=-gh,-gl,-ch,-cl
            else:
                assert gh>=8
            # Optimise by enumerating C, with G at its largest for both objectives.
            independent=min(gh+ch,gh-cl)
            jointly=max(min(gh+c,gh-c) for c in range(cl,ch+1))
            assert jointly==min(independent,gh)
            results.append(dict(direction=direction,cap=r['cap'],Glo=gl,Ghi=gh,Clo=cl,Chi=ch,
                                marginal_ceiling=independent,joint_ceiling=jointly,
                                weak_gap=int(jointly<0<=independent),strict_gap=int(jointly<1<=independent)))
    for direction in ('forward','rollback'):
        rows=[r for r in results if r['direction']==direction]
        assert len(rows)==147
        for name in ['weak_gap','strict_gap']:
            gap=[r['cap'] for r in rows if r[name]]
            print(direction,name,len(gap),gap)
            if direction=='forward':assert not gap
    out=io.StringIO()
    writer=csv.DictWriter(out,fieldnames=list(results[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(results)
    file=HERE/'sensitivity.csv'
    if '--write' in sys.argv:file.write_bytes(out.getvalue().encode())
    assert file.read_bytes()==out.getvalue().encode()


def observation_counts():
    from collections import Counter
    with (HERE/'paired/runs.tsv').open(newline='') as stream:
        records=list(csv.DictReader(stream,delimiter='\t'))
    assert len(records)==4088 and sum(int(r['boundaries']) for r in records)==10108
    extra=Counter(r['interpreter'] for r in records if r['last']!=r['exit'])
    assert extra=={'trace':768,'rico':1022,'book':768,'cs154':1022}
    with (HERE/'witness.csv').open(newline='') as stream:
        cells=list(csv.DictReader(stream))
    for cap, expected in [('452',(510,260,250)), ('1305',(277,267,10))]:
        words=Counter(r['word'] for r in cells if r['cap']==cap)
        freq=Counter(words.values())
        assert (len(words),freq[2],freq[1])==expected
    print('Boundary and witness counts verified.')


def paired_baseline():
    old=table('cases.tsv')
    new=table('both.tsv')
    keys=sorted(old,key=lambda x:(0 if x=='lambda' else len(x),x))
    def row(k):
        a,b=old[k],new[k]
        return dict(case=k, task=a['exact'], source=a['direct'], old=a['historical'], new=b['slide_prototype'])
    full=[row(k) for k in keys]
    conflict=[r for r in full if r['source']!=r['task']]
    unanimous=[r for r in full if len({r[x] for x in ['task','source','old','new']})==1]
    assert (len(conflict),len(unanimous))==(240,263)
    selected={r['case'] for r in conflict+unanimous[:32]}
    def pairs(ids):
        rec=[r if r['case'] in ids else dict(r,old='NA',new='NA') for r in full]
        return evaluate(rec)[0]
    candidate=pairs(selected)
    assert candidate['tradeoff']['forced'] and candidate['tradeoff']['minimum_cells']==2*len(selected)==544
    paired_at_452={k for k in keys if max(int(old[k]['historical_micro']), int(new[k]['slide_micro']))<=452}
    short=pairs(paired_at_452)
    assert len(paired_at_452)==275 and not short['tradeoff']['forced']
    print('Full pairs at 452:',short['bounds'],'Selected pairs at end:',candidate['bounds'])


if __name__=='__main__':
    if not __debug__:sys.exit('Enable assertions')
    analyse()
    observation_counts()
    paired_baseline()
