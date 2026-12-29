"""Targeted out-of-panel check. See plan.md. Run as a module from the project root."""
import argparse
from collections import Counter
from pathlib import Path
import json
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
from hashlib import sha256

from independent.programs import prepared, prefix
from v2experiment.unary.study import ROOT, ARCHIVE, HASHES, original, pair, read_table, tsv
from v2experiment.flag import update

HERE=Path(__file__).resolve().parent
BOUND=64
EDITS=('erase_007','erase_095')


def grammar(batch):
    seen=set()
    bad=[]
    for x in batch:
        step=int(x['step'])
        if not x['data'] or step<0 or step in seen:continue
        seen.add(step)
        if update(False,x['data']):bad.append(step)
    return dict(inspected=len(seen),grammar_bad=len(bad),first_bad=bad[0] if bad else 'NA')


def save(tmp,name,rows):
    tsv(tmp/name,list(rows[0]),[list(x.values()) for x in rows])


def snapshots(tag,key,batch):
    last=-1
    for x in batch:
        step=int(x['step'])
        if not x['data'] or step<0 or step==last:continue
        assert step==last+1
        last=step
        yield dict(variant=tag,case=key,step=step,micro=x['micro'],T2=x['data'])


def study(tmp,paths,local):
    assert all(sha256(p.read_bytes()).hexdigest()==HASHES[k] for k,p in paths.items())
    data=[(k,m,w,o,prefix(t,BOUND)) for k,m,w,o,t in prepared(local)]
    assert len(data)==127
    subprocess.run(['javac','-encoding','UTF-8','-cp',paths['jar'],'-d',tmp,
                    ROOT/'comparison/CompareJflap.java',ROOT/'observables/Snapshot.java',
                    ROOT/'architecture/Run.java',ROOT/'v2experiment/unary/Physical.java'],check=True)
    edits=original.interventions(paths['rico'],tmp)
    assert read_table(ARCHIVE/'edits.tsv')==read_table(tmp/'edits.tsv')
    save(tmp,'edits.tsv',[x for x in read_table(tmp/'edits.tsv') if x['variant'] in EDITS])
    base=original.run(paths,tmp,data,'base',BOUND)
    admitted=[];cases={};clean=[];checks=[];frames=[]
    for rec in data:
        k,m,w,o,rows=rec
        ref=original.source(m,rows)
        unary=base['rico',k]
        frames.extend(snapshots('clean',k,unary))
        a=original.interpret(m,unary)
        b=original.interpret(m,base['trace',k])
        ok=a==ref and b==ref
        last=unary[-1]
        clean.append(dict(case=k,ref=ref.end,rico=a.end,prototype=b.end,admitted=int(ok),
                          micro=last['micro'],steps=last['step'],**grammar(unary)))
        if ok:
            admitted.append(rec)
            cases[k]=(ref,last)
    print('Clean controls:',len(clean),'admitted',len(admitted),'flag',sum(r['grammar_bad'] for r in clean),flush=True)
    save(tmp,'clean.tsv',clean)
    batch=original.run(paths,tmp,admitted,'variants',BOUND)
    selected=[]
    for v in EDITS:
        for k,model,*_ in admitted:
            ref,last=cases[k]
            active=edits[v] in last['sites'].split(',')
            observed=batch[v,k]
            r=pair(k,v,edits[v],model,observed,ref,active,False)
            r['program']=k.split('_')[0]
            frames.extend(snapshots(v,k,observed))
            r.update(grammar(observed))
            checks.append(r)
            if active and r['raw_D']==0:
                selected.append([v,k,r['control'],last['micro'],last['step'],r['micro'],r['u_steps']])
    save(tmp,'pairs.tsv',checks)
    save(tmp,'snapshots.tsv',frames)
    tsv(tmp/'selected.tsv',['variant','case','control','base_micro','base_steps','micro','steps'],selected)
    with (tmp/'physical.tsv').open('wb') as out:
        subprocess.run(['java','-Djava.awt.headless=true','-Dfile.encoding=UTF-8','-Xmx768m',
                        '-cp',os.pathsep.join(map(str,[tmp,paths['jar']])),'Physical',tmp,paths['rico']],stdout=out,check=True)
    p=read_table(tmp/'physical.tsv')
    assert len(p)==len(selected)
    save(tmp,'physical.tsv',p)


def summary(folder):
    clean=read_table(folder/'clean.tsv')
    pairs=read_table(folder/'pairs.tsv')
    phy=read_table(folder/'physical.tsv')
    assert len(clean)==len({x['case'] for x in clean})==127
    keys={x['case'] for x in clean if x['admitted']=='1'}
    assert len(pairs)==2*len(keys)
    info=dict(clean_inputs=len(clean),admitted=len(keys),clean_actions_plus_load=sum(int(x['inspected']) for x in clean),
              clean_flags=sum(int(r['grammar_bad'])>0 for r in clean),clean_outcomes=dict(Counter(r['rico'] for r in clean)))
    for v in EDITS:
        panel=[r for r in pairs if r['variant']==v]
        assert {r['case'] for r in panel}==keys
        active={x['case']:x for x in panel if x['active']=='1'}
        same=[x for x in phy if x['variant']==v]
        assert {x['case'] for x in same}=={k for k,x in active.items() if x['raw_D']=='0'}
        exact=[x['case'] for x in same if all(x[a]=='1' for a in list(x)[2:])]
        extra=[x['case'] for x in same if x['T2']==x['micro']=='1' and x['case'] not in exact]
        assert all(active[k]['raw_end'] in ('A','R') for k in exact)
        info[v]=dict(active=len(active),decoded=dict(Counter(x['status'] for x in active.values())),
                     raw=dict(Counter(x['raw_end'] for x in active.values())),matched_verdict=len(same),
                     decoded_FC_misses=sum(x['FC']=='0' and x['A']=='1' for x in active.values()),
                     flags=sum(int(x['grammar_bad'])>0 for x in active.values()),same_signature=len(exact),
                     masked_by_task=dict(Counter(active[k]['program'] for k in exact if int(active[k]['grammar_bad'])>0)),
                     first_interior=sum(0<int(active[k]['first_bad'])<int(active[k]['u_steps']) for k in exact if active[k]['first_bad']!='NA'),
                     reduced_check_extra_misses=extra)
    return info


if __name__=='__main__':
    if not __debug__:sys.exit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jar',type=Path)
    parser.add_argument('--rico',type=Path)
    parser.add_argument('--local',type=Path)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    if args.jar or args.rico:
        with TemporaryDirectory() as temp:
            tmp=Path(temp)
            study(tmp,dict(jar=args.jar.resolve(),rico=args.rico.resolve(),trace=ROOT/'model/mtu.jff'),args.local)
            for name in ('clean.tsv','pairs.tsv','physical.tsv','snapshots.tsv'):
                if args.write and not (HERE/name).exists():(HERE/name).write_bytes((tmp/name).read_bytes())
                assert read_table(HERE/name)==read_table(tmp/name)
    report=summary(HERE)
    dest=HERE/'summary.json'
    if args.write:dest.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    assert report==json.loads(dest.read_bytes())
    print(report)
