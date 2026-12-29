"""Check the manuscript's rows, retained information, constructed controls and denominators."""
import collections
import json
import sys
from v2experiment.analysis import HERE, rows, analysis
from v2experiment.flag import audit


def check():
    r=analysis()
    assert r==json.loads((HERE/'analysis.json').read_bytes()) and r['criterion']=='met'
    for model,folder,n in [('prototype','prototype/results',82),('unary','unary/external',50)]:
        base=HERE/folder
        d=rows(base/'pairs.tsv')
        baseline=rows(base/'baseline.tsv')
        b=[x for x in baseline if x.get('model','rico')=='rico']
        assert len(b)==204 and sum(int(x['views']) for x in b)==5412
        assert all(x['end']=='A' and x.get('agrees','1')=='1' for x in baseline)
        assert len(d)==204*n
        ok=[x for x in d if x['active']=='1' and x['status']=='complete']
        assert all(x['A']=='1' for x in ok)
        assert {x['variant'] for x in ok if x['F']=='1'}=={x['variant'] for x in ok}
        assert all(x['FC']=='1' or x['first']=='0' for x in ok)
        print(model, 'activated and complete',len(ok), 'variants',len({x['variant'] for x in ok}))
        if model=='prototype':
            assert sum(int(x['counter_checks']) for x in d)==450239
            assert all(x['prefix_diff']=='1' for x in d if x['status']=='BOUND')
            continue
        new=[x for x in ok if x['FC']=='0']
        a=rows(base/'witnesses.tsv')
        key=lambda x:(x['case'],x['variant'])
        first={key(x):x for x in a}
        assert len(a)==len(first)==len(new)==9 and all(x['variant']=='erase_007' for x in new)
        for x in new:
            z=first[key(x)]
            assert z['diff_steps'].split(',')[0]=='0'
            assert (x['T']=='1')==(z['ref_history']!=z['u_history'])
        target=[x for x in d if x['variant']=='erase_095' and x['active']=='1']
        assert len(target)==180
        assert all(x['status']=='INVALID' and x['raw_D']=='0' and x['ref_steps']==x['u_steps'] for x in target)
        assert collections.Counter(x['local_valid'] for x in target)=={'0':89,'1':91}
    assert {k:audit(k) for k in ['legacy','external']}==json.loads((HERE/'flag.json').read_bytes())
    c=rows(HERE/'controls.tsv')
    assert len([x for x in c if x['phase']=='INVALID'])==6
    for name in ('count','history','interior'):
        clean,guard=([x for x in c if x['case']==name and x['edit']==edit] for edit in ('clean','guard'))
        assert all(clean[-1][k]==guard[-1][k] for k in ('phase','state','head','data','result'))
        assert (len(clean)!=len(guard))==(name=='count')
        assert (clean[-1]['moves']==guard[-1]['moves'])==(name=='interior')
        if name=='interior':
            assert clean[1]['data']!=guard[1]['data'] and clean[0]==dict(guard[0],edit='clean')
    print('Panel membership, sensitivity, physical and control checks passed.')


if __name__=='__main__':
    if not __debug__:sys.exit('Enable assertions')
    check()
