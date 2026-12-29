"""Complete the remaining 48 edits of the fixed challenge. Run offline without arguments."""
from concurrent.futures import ThreadPoolExecutor
import argparse
from collections import Counter
from pathlib import Path
import json
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
from hashlib import sha256
from v3experiment.transfer.study import (ROOT, HERE, HASHES, BOUND, EDITS, ARCHIVE, save, original,
                                        read_table, tsv, prepared, prefix, grammar, pair)

FILES=('extra.tsv','comparisons.tsv')
FIELDS='control steps micro T1 h1 T2 h2 T3 h3 T4 h4'.split()


def block(tmp,paths,configs,admitted,cases,edits):
    with TemporaryDirectory(dir=tmp) as folder:
        sub=Path(folder)
        save(sub,'edits.tsv',configs)
        for f in [*tmp.glob('*.class'),tmp/'guards.tsv']:
            (sub/f.name).write_bytes(f.read_bytes())
        obs=original.run(paths,sub,admitted,'variants',BOUND)
        out=[];sel=[]
        for e in configs:
            v=e['variant']
            for k,m,*_ in admitted:
                ref,last=cases[k]
                active=edits[v] in last['sites'].split(',')
                batch=obs.pop((v,k))
                r=pair(k,v,edits[v],m,batch,ref,active,False)
                r['program']=k.split('_')[0]
                r.update(grammar(batch))
                out.append(r)
                if active and r['raw_D']==0:
                    sel.append([v,k,r['control'],last['micro'],last['step'],r['micro'],r['u_steps']])
        assert not obs
        tsv(sub/'selected.tsv',['variant','case','control','base_micro','base_steps','micro','steps'],sel)
        with (sub/'physical.tsv').open('wb') as stream:
            subprocess.run(['java','-Djava.awt.headless=true','-Dfile.encoding=UTF-8','-Xmx384m',
                            '-cp',os.pathsep.join(map(str,[sub,paths['jar']])),'Physical',sub,paths['rico']],stdout=stream,check=True)
        p=read_table(sub/'physical.tsv')
        assert len(p)==len(sel)
        print('Checked',configs[0]['variant'],len(out),len(p),flush=True)
        return out,p


def study(tmp,paths,local,jobs):
    assert all(sha256(p.read_bytes()).hexdigest()==HASHES[k] for k,p in paths.items())
    data=[(k,m,w,o,prefix(t,BOUND)) for k,m,w,o,t in prepared(local)]
    subprocess.run(['javac','-encoding','UTF-8','-cp',paths['jar'],'-d',tmp,
                    ROOT/'comparison/CompareJflap.java',ROOT/'observables/Snapshot.java',
                    ROOT/'architecture/Run.java',ROOT/'v2experiment/unary/Physical.java'],check=True)
    edits=original.interventions(paths['rico'],tmp)
    ops=read_table(tmp/'edits.tsv')
    assert ops==read_table(ARCHIVE/'edits.tsv')
    ops=[x for x in ops if x['variant'] not in EDITS]
    assert len(ops)==48
    base=original.run(paths,tmp,data,'base',BOUND)
    cases={}
    for rec,r in zip(data,read_table(HERE/'clean.tsv'),strict=True):
        k,m,w,o,rows=rec
        ref=original.source(m,rows)
        unary=base['rico',k]
        assert original.interpret(m,unary)==original.interpret(m,base['trace',k])==ref
        assert r['case']==k and r['micro']==unary[-1]['micro'] and r['admitted']=='1'
        assert grammar(unary)['grammar_bad']==0
        cases[k]=(ref,unary[-1])
    out=[];physical=[]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        results=[pool.submit(block,tmp,paths,ops[j:j+4],data,cases,edits) for j in range(0,48,4)]
        for f in results:
            a,b=f.result()
            out.extend(a);physical.extend(b)
    save(tmp,FILES[0],out)
    save(tmp,FILES[1],physical)


def aggregate(d,p):
    key=lambda x:(x['variant'],x['case'])
    assert len(d)==len({key(x) for x in d})==127*len({x['variant'] for x in d})
    act=[r for r in d if r['active']=='1']
    known=[r for r in act if r['ref_end'] in ('A','R')]
    ends=[r for r in known if r['raw_end'] in ('A','R')]
    assert len(p)==len({key(x) for x in p})
    assert {key(x) for x in p}=={key(x) for x in ends if x['raw_D']=='0'}
    assert all((x['raw_D']=='0')==(x['raw_end']==x['ref_end']) for x in ends)
    assert all(x[f] in ('0','1') for x in p for f in FIELDS)
    equal={key(x) for x in p if all(x[f]=='1' for f in FIELDS)}
    missed={'/'.join(key(x)):[f for f in FIELDS if x[f]=='0'] for x in p
            if x['micro']==x['T2']=='1' and key(x) not in equal}
    ok=[r for r in known if r['status']=='complete']
    flagged=[r for r in ends if key(r) in equal and int(r['grammar_bad'])>0]
    v=lambda rows:len(set(r['variant'] for r in rows))
    return dict(attempts=len(d),active=len(act),active_edits=v(act),reference_cutoffs=len(act)-len(known),
                clean_verdict=len(known),both_exit=len(ends),same_verdict=len(p),physical_differences=len(ends)-len(equal),
                identical=len(equal),identical_by_variant=dict(Counter(k[0] for k in equal)),
                reduced_misses=missed,flagged_equal=len(flagged),outcomes=dict(Counter(r['status'] for r in act)),
                eligible=len(ok),eligible_edits=v(ok),FC=sum(r['FC']=='1' for r in ok),A=sum(r['A']=='1' for r in ok),
                detected_edits=v([r for r in ends if key(r) not in equal]),
                flags_by_edit=dict(Counter(r['variant'] for r in flagged)))


def verify():
    a,b=(read_table(HERE/name) for name in FILES)
    c,d=(read_table(HERE/name) for name in ('pairs.tsv','physical.tsv'))
    assert len({r['variant'] for r in a})==48 and not any(r['variant'] in EDITS for r in a)
    return dict(challenge=aggregate(a,b),targeted=aggregate(c,d),combined=aggregate(a+c,b+d))


if __name__=='__main__':
    if not __debug__:sys.exit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jar',type=Path)
    parser.add_argument('--rico',type=Path)
    parser.add_argument('--local',type=Path)
    parser.add_argument('--jobs',type=int,default=2)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    if args.jar or args.rico:
        with TemporaryDirectory() as temp:
            tmp=Path(temp)
            study(tmp,dict(jar=args.jar.resolve(),rico=args.rico.resolve(),trace=ROOT/'model/mtu.jff'),args.local,args.jobs)
            for name in FILES:
                if args.write:(HERE/name).write_bytes((tmp/name).read_bytes())
                assert read_table(HERE/name)==read_table(tmp/name)
    report=verify()
    dest=HERE/'extension.json'
    if args.write:dest.write_bytes((json.dumps(report,indent=2,sort_keys=True)+'\n').encode())
    assert report==json.loads(dest.read_bytes())
    print(str(report)[:900])
