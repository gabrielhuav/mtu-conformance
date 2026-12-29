"""Independent tabulation of the recorded rows. No network, no third-party binaries."""
import csv
import hashlib
import json
import random
import statistics
import sys
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
SCORES=('D','F','FC','T','E','A')
SEED=20261229
DRAWS=10000


def rows(path):
    with path.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f,delimiter='\t'))


def count(rows,key):
    return sum(x[key]=='1' for x in rows)


def scores(pool):
    for x in pool:
        assert all(x[k] in ('0','1') for k in SCORES)
        seq=[int(x[k]) for k in SCORES]
        assert seq==sorted(seq)
        assert int(x['FC'])==int(x['F']=='1' or int(x['ref_steps'])!=int(x['u_steps']))
        assert int(x['E'])==int(x['T']=='1' or x['first']=='0')
    detected={key:[x for x in pool if x[key]=='1'] for key in SCORES}
    report={'n':len(pool),'pairs':{},'cells':{},'variants':{},'programs':{},'increment':{}}
    for key,part in detected.items():
        report['pairs'][key]=len(part)
        report['cells'][key]=len({(x['variant'],x['program']) for x in part})
        report['programs'][key]=len({x['program'] for x in part})
        report['variants'][key]=len({x['variant'] for x in part})
    for k0,k1 in zip(SCORES,SCORES[1:]):
        inc=[x for x in detected[k1] if x[k0]=='0']
        group=dict(n=len(inc),programs=len({x['program'] for x in inc}),
                   variants=dict(sorted(Counter(x['variant'] for x in inc).items())))
        if k1=='A':
            group['interior_cells']=dict(sorted(Counter(
                x['program']+'/'+x['variant'] for x in inc).items()))
        report['increment'][k1+'-'+k0]=group
    return report


def old_prototype(src,expected):
    pairs=rows(ROOT/src)
    assert len(pairs)==expected
    result=[]
    for x in pairs:
        if x['terminal']=='NA':continue
        x.update(D=x['decision'],F=x['configuration'],T=x['terminal'],A=x['all'],
                 FC=str(int(x['configuration']=='1' or x['ref_steps']!=x['u_steps'])),
                 E=str(int(x['terminal']=='1' or x['first']=='0')))
        result.append(x)
    r=scores(result)
    for unit in ('variants','cells'):
        def keys(k):
            return {((x['program'],x['variant']) if unit=='cells' else x['variant'])
                    for x in result if x[k]=='1'}
        assert keys('F')==keys('A')
    return r


def late_read(folder):
    records=rows(folder/'pairs.tsv')
    bad=[x for x in records if x['status']=='INVALID']
    exits=[x for x in bad if x['raw_end'] in ('A','R')]
    same=[x for x in exits if x['raw_D']=='0']
    equal=[x for x in same if x['local_match']=='1']
    timed=[x for x in equal if x['ref_steps']==x['u_steps']]
    snapshots=rows(folder/'invalid_exits.tsv')
    clean={x['case']:x for x in rows(folder/'clean_exits.tsv')}
    post=rows(folder/'posthoc.tsv')
    assert len(post)==len(same)
    out=[]
    for x,z in zip(exits,snapshots,strict=True):
        assert (x['case'],x['variant'])==(z['case'],z['variant'])
        if x['raw_D']!='0':continue
        y=clean[x['case']]
        assert y['raw_end']==x['raw_end'] and y['control']==x['control']
        if y['T2']==z['exit_T2'] and y['T3']==z['exit_T3']:
            assert x['local_match']=='1'
            out.append(x)
    out2=[x for x in out if x['ref_steps']==x['u_steps'] and clean[x['case']]['micro']==x['micro']]
    interior=[x for x in out2 if 0<int(x['invalid_step'])<int(x['u_steps']) and x['prefix_diff']=='0']
    assert len(interior)==sum(all(a[f]=='1' for f in ('same_T2','same_T3','same_steps','same_micro','interior'))
                             and a['prefix_diff']=='0' for a in post)
    return dict(invalid=len(bad),physical_exits=len(exits),same_verdict=len(same),
                same_valid=count(same,'local_valid'),same_relative=len(equal),
                same_relative_and_steps=len(timed),same_T2_T3=len(out),same_T2_T3_and_counts=len(out2),
                matching_prefix_interior=len(interior),interior_by_variant=dict(Counter(x['variant'] for x in interior)))


def primary(path,manifest,n):
    data=rows(path)
    ids=[x['program'] for x in manifest]
    assert len(set(ids))==len(ids)==204 and len(data)==n*len(ids)
    assert {x['program'] for x in data}==set(ids)
    assert len({(x['program'],x['variant']) for x in data})==len(data)
    assert len({x['variant'] for x in data})==n
    lengths={x['program']:x['steps'] for x in manifest}
    assert all(x['ref_steps']==lengths[x['program']] and x['ref_end']=='A' for x in data)
    assert all(x['status']=='complete' or x['A']=='NA' for x in data)
    assert all(x['active']=='1' or (x['status']=='complete' and x['A']=='0') for x in data)
    assert not any(x['status'] in ('ERROR','LIMIT') for x in data)
    active=[x for x in data if x['active']=='1']
    ok=[x for x in active if x['status']=='complete']
    assert all((x['ref_end']!=x['u_end'])==(x['D']=='1') for x in ok)
    invalid=sum(x['status']=='INVALID' for x in active)
    out=dict(attempts=len(data),active=len(active),active_variants=len({x['variant'] for x in active}),
             active_outcomes=dict(sorted(Counter(x['status'] for x in active).items())),active_complete=scores(ok))
    for label in ('short','long'):
        keys={x['program'] for x in manifest if x['panel']==label}
        subset=[x for x in ok if x['program'] in keys]
        out[label]=dict(programs=len(keys),active=sum(x['program'] in keys for x in active),
                        active_complete=len(subset),scores={k:count(subset,k) for k in SCORES})
    if 'counter_disagreements' in ok[0]:
        assert all(x['counter_disagreements']=='0' and not x['incident'] for x in data)
    out['invalid_inclusive_denominator']=count(ok,'A')+invalid
    out['invalid_inclusive_FC']=count(ok,'FC')/out['invalid_inclusive_denominator']
    out['FC_over_A']=count(ok,'FC')/count(ok,'A')
    out['F_over_A']=count(ok,'F')/count(ok,'A')
    numer=Counter(x['program'] for x in ok if x['FC']=='1')
    denom=Counter(x['program'] for x in ok if x['A']=='1')
    final=Counter(x['program'] for x in ok if x['F']=='1')
    vectors=[(numer[k],denom[k],final[k]) for k in ids]
    return out,vectors


def bootstrap(prototype,unary):
    rng=random.Random(SEED)
    values=[[],[]]
    fvalues=[[],[]]
    for _ in range(DRAWS):
        ids=rng.choices(range(204),k=204)
        for group,panel in enumerate([prototype,unary]):
            n,d,f=map(sum,zip(*(panel[i] for i in ids)))
            if d:
                values[group].append(n/d)
                fvalues[group].append(f/d)
    def ci(a):
        q=statistics.quantiles(a,n=1000,method='inclusive')
        return [q[24],q[974]]
    return [dict(FC=ci(v),F=ci(f),undefined=DRAWS-len(v)) for v,f in zip(values,fvalues)]


def analysis():
    assert hashlib.sha256((HERE/'programs.tsv').read_bytes()).hexdigest()=='9f410e3d6e7012d081a96a22200d45b273b26d1d62325f66095c90b82ee0ea72'
    manifest=rows(HERE/'programs.tsv')
    old_catalog=old_prototype('replication/results/pairs.tsv',6806)
    old_tasks=old_prototype('independent/results/pairs32.tsv',10414)
    old_unary=rows(HERE/'unary/legacy/pairs.tsv')
    assert len(old_unary)==4150
    old=scores([x for x in old_unary if x['status']=='complete'])
    proto,u=primary(HERE/'prototype/results/pairs.tsv',manifest,82)
    unary,v=primary(HERE/'unary/external/pairs.tsv',manifest,50)
    for report,interval in zip([proto,unary],bootstrap(u,v)):
        report['bootstrap']=interval
    passes=all(x['FC_over_A']>=.95 and x['bootstrap']['FC'][0]>.90 for x in [proto,unary])
    fails=any(x['FC_over_A']<.90 for x in [proto,unary])
    return dict(catalog32=old_catalog,transducers32=old_tasks,unary32=old,
                legacy_recovery=late_read(HERE/'unary/legacy'),prototype=proto,unary=unary,
                external_recovery=late_read(HERE/'unary/external'),
                criterion='met' if passes else 'contradicted' if fails else 'inconclusive')


if __name__=='__main__':
    if not __debug__:sys.exit('Enable assertions')
    report=analysis()
    dest=HERE/'analysis.json'
    if '--write' in sys.argv:
        dest.write_bytes((json.dumps(report,indent=2,ensure_ascii=False)+'\n').encode())
    assert json.loads(dest.read_text(encoding='utf8'))==report
    for k in ('prototype','unary'):
        r=report[k]
        print(k,r['active_outcomes'],r['active_complete']['pairs'],r['bootstrap'])
    print('FC criterion:',report['criterion'])
    print('exit checks:',report['external_recovery'])
