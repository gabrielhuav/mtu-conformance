"""Join by case, always comparing physical fields within one interpreter."""
from pathlib import Path
import csv
from collections import Counter


def compare(root, out):
    def rows(name):
        with (root / (name + '.tsv')).open(encoding='utf8', newline='') as f:
            return list(csv.DictReader(f, delimiter='\t'))

    def unique(items):
        index = {x["case"]: x for x in items}
        assert len(index) == len(items)
        return index

    u, flags = [], []
    for folder in ('v2experiment/unary/external/', 'v3experiment/transfer/'):
        u.extend(x for x in rows(folder+'pairs') if x['variant']=='erase_095')
        flags.extend(x for x in rows(folder+'physical') if x['variant']=='erase_095')
    unary, bits = unique(u), unique(flags)
    prefix = 'research-audit/rodger/'
    controls = unique(rows(prefix+'controls'))
    all_pairs = rows(prefix+'pairs')
    r17 = unique([x for x in all_pairs if x['edit']=='17'])
    extensions = Counter(x['case'] for x in rows('v3experiment/context/returns'))
    assert len(unary)==331 and unary.keys()==r17.keys()==controls.keys()
    assert set(extensions) <= set(unary)
    fields = 'control steps micro T1 h1 T2 h2 T3 h3 T4 h4'.split()
    result = []
    for key, a in unary.items():
        b, c = r17[key], controls[key]
        assert int(c['h17']) == extensions[key]
        assert a['active']==b['active']==str(int(extensions[key]>0))
        if a['active']=='0':
            continue
        assert a['invalid_step']==b['bad'] and 0<int(b['bad'])<int(c['ref_steps'])
        assert b['outcome']=='STUCK' and b['read2']=='_' and b['control']=='2' and b['h17']=='1'
        if key in bits:
            row = bits.pop(key)
            assert a['ref_end']==a['raw_end'] and a['ref_end'] in ('A','R')
            diff = [f for f in fields if row[f]=='0']
            assert diff in ([], ['T2'])
            kind='T2' if diff else 'same'
        else:
            assert key=='dup_1111' and a['raw_end']=='BOUND' and c['outcome']=='LIMIT'
            kind='limit'
        result.append(dict(panel=b['panel'],case=key,extensions=extensions[key],
                           unary_first_bad=a['invalid_step'],book_first_bad=b['bad'],
                           unary_exit=kind,book_end=b['outcome'],book_stop=b['micro']))
    assert not bits and len(result)==298 and sum(extensions.values())==533
    assert Counter(x['unary_exit'] for x in result)=={'T2':89,'same':208,'limit':1}
    active=[x for x in all_pairs if x['active']=='1']
    assert len(active)==1180 and sum(x['ref'] in ('A','R') for x in active)==1176
    assert all(x['outcome']=='STUCK' and x['read2']=='_' for x in active)
    assert sum(x['nbad']=='0' for x in active)==786
    with (out/'matched_extensions.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(result[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(result)
    print('298 active cases matched by first bad boundary, 533 clean extensions.')
