"""Recalculate reported results from archived rows, with no network, Java or TeX."""
import csv
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
if not __debug__:
    sys.exit("Re-enable Python assertions.")


def rows(name):
    with (ROOT / name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def number(data, field):
    return sum(int(row[field]) for row in data)


manifest = ROOT / 'SHA256SUMS'
if manifest.exists():
    for line in manifest.read_text(encoding='utf8').splitlines():
        h, file = line.split("  ", 1)
        assert hashlib.sha256((ROOT / file).read_bytes()).hexdigest() == h, file
    print('Package integrity verified.')
for script in ['manuscript/audit.py', 'observation_cost/measure.py']:
    subprocess.run([sys.executable, '-B', str(ROOT/script), '--verify'],
                   cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
lr = [x for x in rows('rodger/results/cases.tsv') if x['group'] == 'LR']
assert (len(lr), number(lr,'steps'), number(lr,'views')) == (877,1333,2210)
assert Counter(x['event'] for x in lr) == {'A':442,'R':435}
assert sum(x['steps']=='0' for x in lr) == 357
for name, values in zip(('trace', 'book', 'rico', 'cs154'),
                        [(120896,96,1171),(216166,198,2051),(482156,492,3015),(4170464,3998,37998)]):
    counts = [int(x[name+'_micro']) for x in lr]
    assert (sum(counts),median(counts),max(counts)) == values
print('Table 2: four interpreters, 877 cases, 2210 source configurations each.')
for path, counts in [
    ('replication/results/pairs.tsv',(5966,1003,1777,1787,1799,1807,564,47)),
    ('independent/results/pairs32.tsv',(9427,1579,3906,3910,3918,3928,679,73)),
    ('independent/results/pairs64.tsv',(9853,1685,4104,4108,4116,4126,505,73)),
    ('architecture/results/pairs.tsv',(1253,100,366,377,379,379,226,11))]:
    data = rows(path)
    ok = [x for x in data if x['terminal'] != 'NA']
    extra = [x for x in ok if x['all']=='1' and x['terminal']=='0']
    d,f,t,a = [number(ok,k) for k in ('decision','configuration','terminal','all')]
    e = t + sum(x['first']=='0' for x in extra)
    excluded = sum(x['terminal']=='NA' and x['prefix_diff']=='1' for x in data)
    variants = {x['variant'] for x in ok if x['all']=='1'}
    assert variants == {x['variant'] for x in ok if x['terminal']=='1'}
    assert max(int(x['first']) for x in extra) <= 4
    computed = (len(ok),d,f,t,e,a,excluded,len(variants))
    assert computed == counts, (path, computed)
    if 'u_steps' in data[0]:
        prefix = [x for x in data if x['terminal']=='NA' and x['prefix_diff']=='1']
        early = [x for x in prefix if int(x['first'])>min(int(x['u_steps']),int(x['ref_steps']))]
        assert all(x['u_end']=='REJECT' and x['ref_end']=='READY'
                   and int(x['first'])==int(x['u_steps'])+1 for x in early)
        breakdown = {'pairs.tsv':(540,24),'pairs32.tsv':(663,16),'pairs64.tsv':(503,2)}
        assert (len(prefix)-len(early),len(early)) == breakdown[Path(path).name]
    print('Table 3:', path, 'D/F/T/E/A', d,f,t,e,a,'interior',a-e)
    if path.startswith('architecture'):
        assert Counter(x['status'] for x in data) == {
            'INVALID':2031,'STUCK':578,'BOUND':270,'ref_bound':18,'complete':1253}
        assert number(ok,'active') == 379
    if 'pairs32' in path:
        expected = dict(inc=(2346,791,801,10),dup=(156,44,44,0),add=(729,276,276,0),
                        sub=(456,198,198,0),rev=(1030,581,581,0),ins=(2340,964,964,0),
                        **{'del':(2370,1056,1064,0)})
        assert set(expected)=={x['program'] for x in data}
        for program, values in expected.items():
            part = [x for x in ok if x['program']==program]
            gain = sum(x['program']==program and x['first']!='0' for x in extra)
            assert (len(part),number(part,'terminal'),number(part,'all'),gain) == values
            endpoints = number(part,'terminal') + sum(x['program']==program and x['first']=='0'
                                                     for x in extra)
            assert endpoints == values[2]-values[3]
        print('Table 4: seven transducers verified.')
    if path.startswith('replication') or 'pairs32' in path:
        assert number(ok,'every2') == a and number(ok,'every4') == a-2
coverage = rows('replication/coverage/coverage.tsv')
assert Counter(x['status'] for x in coverage)==dict(inactive=4147,detected=1807,
    cut_prefix_diff=564,cut_inactive=270,active_undetected=12,cut_active=6)
assert sum(int(x['hits'])>0 for x in coverage)==2389
cases = rows('source_case/results/cases.tsv')
for ver, expected in [('published',(52,10)),('hypothesis',(0,0))]:
    subset = [x for x in cases if x['version']==ver]
    assert len(subset)==511
    for x in subset:
        w = '' if x['word']=='lambda' else x['word']
        assert x['expected']==('A' if w==w[::-1] else 'R')
        assert x['observed'] in ('A','R')
    assert tuple(sum(x['observed']==k and x['expected']!=k for x in subset)
                 for k in ('A','R'))==expected
order = rows('replication/order.tsv')
assert len(order)==18 and number(order,'views')==414 and number(order,'hits')==31
for x in order:
    assert int(x['source_base'])-int(x['source_alternative'])==int(x['source_gap'])==28*int(x['hits'])
    assert int(x['normalized_gap'])==56*int(x['hits'])
trials = rows('cost_trials/results/trials.tsv')
obs = defaultdict(list)
for x in rows('cost_trials/results/views.tsv'):
    obs[x['id']].append(x)
assert len(trials)==len(obs)==760 and sum(map(len,obs.values()))==4104
assert Counter(x['arm'] for x in trials)=={'same_action':380,'write_control':380}
for x in trials:
    b,i,j,f,hits = [int(x[k]) for k in ['b','i','j','accepts','hits']]
    length = 2*b+6
    p = list(map(int,x['p'].split(',')))
    assert len(p)==j-i and all(1<=bit<=b+1 for bit in p)
    delta = sum(length+bit for bit in p)+(1-f)*(j-i)*length
    assert delta*hits==int(x['observed_gap'])==int(x['clean'])-int(x['early'])
    views = obs[x['id']]
    assert len(views)==int(x['views'])
    assert all(v['same_view']=='1' for v in views)==(x['arm']=='same_action')
    for v in views:
        assert delta*int(v['hits'])==int(v['clean'])-int(v['early'])==int(v['observed_gap'])
same = [x for x in trials if x['arm']=='same_action']
assert number(same,'hits')==1368 and number(same,'observed_gap')==134872
print('Cost identity: 760 pairs, 4104 boundaries. Table 5 reproduced from five JVM logs.')
print('All checks passed. These checks use archived rows and do not execute JFLAP.')
