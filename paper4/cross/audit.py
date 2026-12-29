"""Offline tabulation from case records. Add --legacy in a full checkout."""
import argparse
import csv
from collections import Counter
from itertools import product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    with path.open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def index(path, key):
    data = read(path)
    result = {x[key]: x for x in data}
    assert len(result) == len(data)
    return result


def words(low, high):
    for n in range(low, high + 1):
        for t in product('01', repeat=n):
            yield ''.join(t)


def transducers():
    for s in words(1, 4):
        output = format(int(s, 2)+1, '0'+str(len(s))+'b')
        yield 'inc', s, output, len(s)-len(output)
        yield 'ins', s, '1'+s, 0
        yield 'del', s, s[1:], 0
    for s in words(1, 3):
        yield 'rev', s, s[::-1], len(s)
    for a in range(1, 5):
        s = '1'*a
        yield 'dup', s, s+s, a+1
        for b in range(1, a+1):
            yield 'sub', s+'X'+'1'*b, s[b:], b
        if a < 4:
            for b in range(1, 4):
                yield 'add', s+'X'+'1'*b, s+'1'*b, 1


def legacy(db):
    direct = read(ROOT/'source_case/results/cases.tsv')
    assert len(direct) == 1022
    for y in direct:
        label = 'published' if y['version']=='published' else 'repair'
        x = db[label+'_'+y['word']]
        assert (x['task'], x['source'], x['steps'], x['uses37']) == (
            y['expected'], y['observed'], y['steps'], y['line37_uses'])
    old = index(ROOT/'replication/results/baseline.tsv', 'case')
    book = index(ROOT/'rodger/results/cases.tsv', 'id')
    for w in words(0, 4):
        key = 'pal_'+(w or 'empty')
        x = db['published_'+(w or 'lambda')]
        assert x['prototype_micro']==old[key]['micro']
        assert x['book_micro']==book[key]['book_micro']
    clean = index(ROOT/'independent/results/baseline.tsv', 'case')
    assert len(clean) == 127
    for k, y in clean.items():
        x = db[k]
        assert x['source']==y['direct_cells'] and x['steps']==y['direct_steps_to_halt']
        if k == 'dup_1111':
            assert y['phase64']=='READY' and x['steps']=='65'
        else:
            assert y['phase64']=='ACCEPT' and x['prototype_micro']==y['micro64']
    print('Matched 1,022 historical source records, 31 previously simulated words and 127 transducer controls.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--legacy', action='store_true')
    args = p.parse_args()
    if not __debug__:
        p.error('Enable assertions')
    data = index(HERE/'cases.tsv', 'case')
    assert len(data)==4221
    expected = {}
    for name in ('published', 'repair'):
        for w in words(0, 10):
            word = w or 'lambda'
            expected[name+'_'+word] = (name, word, 'A' if w==w[::-1] else 'R')
    for name, w, value, offset in transducers():
        text = ','.join(f'{offset+i}:{c}' for i,c in enumerate(value))
        expected[name+'_'+w] = (name, w, text)
    assert data.keys()==expected.keys()
    views = Counter()
    fp, fn = Counter(), Counter()
    for k,x in data.items():
        assert expected[k]==(x['program'], x['word'], x['task'])
        pal = x['program'] in ('published','repair')
        n = len(x['word']) if x['word']!='lambda' else 0
        assert x['stratum']==(('0-8' if n<=8 else '9-10') if pal else 'output')
        assert x['source'] in ('A','R') if pal else x['source']==x['task']
        err = int(x['source']!=x['task'])
        assert err==int(x['source_task_error'])
        if err:
            assert x['program']=='published' and int(x['uses37'])>0
            (fp if x['source']=='A' else fn)[n] += 1
        for interpreter in ('prototype','book'):
            assert x[interpreter+'_output']==x['source']
            assert int(x[interpreter+'_task_error'])==err
            assert x[interpreter+'_trace_error']=='0'
            assert 0 < int(x[interpreter+'_micro']) <= 500000
            assert int(x[interpreter+'_views'])==1+int(x['steps'])+int(x['source']=='R')
            views[interpreter] += int(x[interpreter+'_views'])
    lengths = read(HERE/'lengths.tsv')
    assert len(lengths)==15
    for n,row in enumerate(lengths):
        assert int(row['length'])==n and int(row['words'])==2**n
        assert int(row['repair_errors'])==0
        E = int(row['errors'])
        assert E==int(row['FP'])+int(row['FN'])
        assert E==(2**(n-3)+2*int(lengths[n-4]['errors']) if n>=6 else 2*int(n==4))
        if n<=10:
            assert fp[n]==int(row['FP']) and fn[n]==int(row['FN'])
    assert views=={'prototype':78304, 'book':78304}
    assert sum(fp.values())==240 and sum(fn.values())==30
    assert sum(int(x['steps']) for x in data.values())==70449
    print('Checked 4,221 rows, 78,304 observations per interpreter and 270 source errors.')
    if args.legacy:
        legacy(data)


if __name__=='__main__':
    main()
