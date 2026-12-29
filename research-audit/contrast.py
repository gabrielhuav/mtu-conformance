"""Decompose disagreements over the exact same binary cases (standard library)."""
from pathlib import Path
from collections import Counter
from itertools import product
import csv
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent


def read(name):
    with (HERE/'course'/name).open(newline='',encoding='utf8') as f:
        data=list(csv.DictReader(f,delimiter='\t'))
    words={''.join(t) or 'lambda' for i in range(9) for t in product('01',repeat=i)}
    assert len(data)==len(words) and {x['word'] for x in data}==words
    return {x['word']:x for x in data}


def decompose(label, triples):
    assert len(triples)==511 and set(''.join(triples))=={'A','R'}
    counts=Counter(triples)
    d=sum(a!=b for a,b,c in triples)
    s=sum(b!=c for a,b,c in triples)
    t=sum(a!=c for a,b,c in triples)
    both=counts['AAR']+counts['RRA']
    masked=counts['ARA']+counts['RAR']
    inherited=counts['ARR']+counts['RAA']
    assert (d,s,t)==(masked+inherited,both+masked,both+inherited)
    assert d-t==masked-both
    return dict(comparison=label,task_source=d,source_interpreter=s,task_interpreter=t,
                disagreement_with_both=both,masked_source=masked,inherited_source=inherited,
                all_agree=len(triples)-both-masked-inherited)


def main():
    x=read('cases.tsv')
    y=read('both.tsv')
    for w in x:
        assert x[w]['exact']==y[w]['target'] and x[w]['direct']==y[w]['slide_direct']
        assert y[w]['target']==('A' if w.endswith('1') and set(w[:-1])=={'0'} else 'R')
    rows=[decompose('historical_slide',[r['exact']+r['direct']+r['historical'] for r in x.values()])]
    for k in ['slide','exact']:
        rows.append(decompose('prototype_'+k,[r['target']+r[k+'_direct']+r[k+'_prototype'] for r in y.values()]))
    assert [(r['task_source'],r['source_interpreter'],r['task_interpreter']) for r in rows]==[
        (240,248,8),(240,0,240),(0,0,0)]
    with TemporaryDirectory() as d:
        p=Path(d)/'contrast.csv'
        with p.open('w',encoding='utf8',newline='') as f:
            out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(rows)
        target=HERE/p.name
        if not target.exists(): target.write_bytes(p.read_bytes())
        assert p.read_bytes()==target.read_bytes()
        print(p.read_text(encoding='utf8'),end='')


if __name__=='__main__':
    if not __debug__: raise SystemExit('Enable assertions.')
    main()
