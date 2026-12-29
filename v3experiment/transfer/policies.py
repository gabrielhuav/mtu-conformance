"""Regenerate the policy denominators for section 5 from the two disjoint stages."""
from collections import Counter
import json
import sys
from v3experiment.transfer.extend import HERE, FIELDS, read_table


def compute():
    outcomes=read_table(HERE/'pairs.tsv')+read_table(HERE/'extra.tsv')
    flags=read_table(HERE/'physical.tsv')+read_table(HERE/'comparisons.tsv')
    def pair(r):return (r['case'],r['variant'])
    signatures={pair(x):all(x[f]=='1' for f in FIELDS) for x in flags}
    active=[x for x in outcomes if x['active']=='1']
    eligible=[x for x in active if x['ref_end'] in ('A','R')]
    universe={x['variant'] for x in eligible}
    assert (len(active),len(eligible),len(universe))==(5022,4988,44)
    assert set(signatures)=={pair(r) for r in eligible if r['raw_D']=='0'}
    assert len(signatures)==len(flags)
    def alert(r):
        if r['raw_end'] in ('STUCK','BOUND'):return True
        return r['raw_end']!=r['ref_end'] or not signatures[pair(r)]
    result={}
    for name,add in [('exit',()),('with_stall',('STUCK',)),('all',('STUCK','BOUND'))]:
        rows=[r for r in eligible if r['raw_end'] in ('A','R')+add]
        hits=[r for r in rows if alert(r)]
        edits={r['variant'] for r in hits}
        result[name]=dict(considered=len(rows),signals=len(hits),edits=len(edits),unseen=sorted(universe-edits))
    assert [(v['considered'],v['signals'],v['edits']) for v in result.values()]==[
        (2276,2159,29),(3999,3882,40),(4988,4871,43)]
    assert result['all']['unseen']==['erase_095']
    assert sum(x['variant']=='erase_095' and x['status']=='INVALID' for x in active)==118
    fields=Counter((x['micro'],x['T2']) for x in read_table(HERE/'comparisons.tsv'))
    assert fields=={('0','1'):85,('1','0'):10,('0','0'):509}
    return result


if __name__=='__main__':
    if not __debug__:sys.exit('Enable assertions')
    print(json.dumps(compute(),indent=2))
