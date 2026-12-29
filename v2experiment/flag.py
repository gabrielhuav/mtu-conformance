"""Replay the sticky grammar check on archived unary witnesses. Pure Python."""
import json
import re
import sys
from collections import Counter
from pathlib import Path
from v2experiment.analysis import HERE, rows


def update(bad, snapshot):
    # At a source boundary, ignore exterior padding only. '_' is a physical blank.
    tape=snapshot.split(':',1)[1].strip('_')
    return bad or not re.fullmatch(r'0{1,4}(10{1,4})*',tape)


def audit(name):
    base=HERE/'unary'/name
    def key(r):
        return r['variant'],r['case']
    def keyed(filename):
        data=rows(base/filename)
        result={key(x):x for x in data}
        assert len(result)==len(data)
        return result
    raw=keyed('pairs.tsv')
    phys=keyed('physical.tsv')
    post=keyed('posthoc.tsv')
    invalid=keyed('invalid_exits.tsv')
    clean={x['case']:x for x in rows(base/'clean_exits.tsv')}
    assert set(phys)=={k for k,r in raw.items() if r['active']=='1' and r['raw_D']=='0'}
    assert set(post)==set(phys)&set(invalid)
    fields=['control','steps','micro']+list(' '.join(f'T{i} h{i}' for i in range(1,5)).split())
    assert all(r[f] in ('0','1') for r in phys.values() for f in fields)
    match=[k for k,r in phys.items() if all(r[f]=='1' for f in fields)]
    hits=[]
    for k in match:
        if k not in post:continue
        r=raw[k]
        z=invalid[k]
        y=clean[k[1]]
        assert (r['control'],r['u_steps'],r['micro'],z['exit_T2'],z['exit_T3'])==(
            y['control'],y['steps'],y['micro'],y['T2'],y['T3'])
        p=post[k]
        if not (0<int(r['invalid_step'])<int(r['u_steps'])):continue
        if not update(False,z['invalid_T2']):continue
        assert update(True,z['exit_T2']) and not update(False,z['exit_T2'])
        hits.append(k)
    def marked(k):
        return raw[k]['prefix_diff']=='0' and all(post[k][f]=='1' for f in
            ('first_same_micro','first_same_T3','first_missing_separator'))
    return dict(same_decision=len(phys),invalid_same_decision=len(post),equal_exit=len(match),
                equal_exit_invalid=len(set(match)&set(post)),flagged=len(hits),
                missing_separator_only=sum(marked(k) for k in hits),
                distinct_programs=len({raw[k]['program'] for k in hits}),
                by_edit=dict(Counter(k[0] for k in hits)),
                first_bad_steps=dict(Counter(raw[k]['invalid_step'] for k in hits)))


if __name__=='__main__':
    if not __debug__:sys.exit('Enable assertions')
    assert update(False,'5:__00_000') and not update(False,'5:__001000')
    result={name:audit(name) for name in ('legacy','external')}
    path=HERE/'flag.json'
    if '--write' in sys.argv:
        path.write_bytes((json.dumps(result,indent=2)+'\n').encode())
    assert result==json.loads(path.read_bytes())
    print(result)
