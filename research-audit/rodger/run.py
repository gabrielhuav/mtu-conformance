"""Three-tape transfer probe. Run at the root of the repository with Python 3.12."""
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
import re, os, sys, csv, json, subprocess, argparse
from collections import Counter, defaultdict
from hashlib import sha256

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
EDITS=['17','23','29','44']
panels=['bb3','transducers']


def read(p):
    with p.open(newline='',encoding='utf8') as f:return list(csv.DictReader(f,delimiter='\t'))


def write(p,items):
    with p.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(items[0]),delimiter='\t',lineterminator='\n')
        w.writeheader()
        w.writerows(items)


def regenerate(tmp,jar,rf,local):
    from rodger.check import model,encode,project,HASHES
    from independent.programs import prepared,prefix
    from v2experiment.selection import prepared as primary
    assert sha256(jar.read_bytes()).hexdigest()==HASHES['jar']
    xml=model(rf)
    rows=ET.parse(xml).findall('.//transition')
    selected={str(i):(r.findtext('from'),r.findtext('to')) for i,r in enumerate(rows)
              if r.find("read[@tape='2']").text is None and r.find("write[@tape='2']").text=='0'}
    assert selected=={'17':('30','25'),'23':('14','16'),'29':('17','22'),'44':('19','13')}
    for i,e in selected.items():
        assert [x.text for x in rows[int(i)].findall('read')]==['0' if i=='44' else '1',None,'1']
    for state in ['2','13','26']:
        assert {r.find("read[@tape='2']").text for r in rows if r.findtext('from')==state}=={'0','1'}
    cases=list(primary())+[(k,m,w,o,prefix(t,64)) for k,m,w,o,t in prepared(local)]
    assert len(cases)==len(set(r[0] for r in cases))==331
    (tmp/'inputs').write_bytes(''.join('\t'.join((k,*encode(m,w)))+'\n' for k,m,w,_,_ in cases).encode())
    subprocess.run(['javac','-encoding','UTF-8','-cp',jar,'-d',tmp,ROOT/'architecture/Run.java',
                    ROOT/'comparison/CompareJflap.java',ROOT/'observables/Snapshot.java',HERE/'Probe.java'],check=True)
    with (tmp/'results').open('wb') as f:
        subprocess.run(['java','-Djava.awt.headless=true','-Dfile.encoding=UTF-8','-Xmx512m','-cp',
                        os.pathsep.join(map(str,[tmp,jar])),'Probe',xml,tmp/'inputs',tmp/'steps'],stdout=f,check=True)
    traces=defaultdict(list)
    for x in read(tmp/'steps'):traces[x['case'],x['edit']].append(x)
    r=read(tmp/'results')
    assert len(r)==331*5
    result=[];frames=[];controls=[]
    for i,(k,m,w,_,ref) in enumerate(cases):
        clean,*mut=r[i*5:i*5+5]
        assert clean['case']==k and clean['edit']=='-1'
        assert [x['edit'] for x in mut]==EDITS and all(x['case']==k for x in mut)
        obs=traces[k,'-1']
        decoded=True
        for j,(z,y) in enumerate(zip(obs,ref)):
            try:
                q,h,d=project(m,w,z)
                expected={'ACCEPT':'A','REJECT':'R','READY':'LIMIT' if j==len(ref)-1 else 'V'}[y[1]]
                decoded &= (m.codes[q],h,d,z['event'])==(y[2],y[3],y[4],expected)
            except (AssertionError,ValueError,IndexError):
                decoded=False
        decoded &= len(obs)==len(ref)
        common=dict(panel='bb3' if i<204 else 'transducers',program=k if i<204 else k.split('_')[0])
        controls.append(dict(**common,**clean,views=len(obs),ref_steps=ref[-1][0],reference=ref[-1][1],agrees=int(decoded)))
        for z in mut:
            active=int(int(clean['h'+z['edit']])>0)
            assert active or all(clean[f]==z[f] for f in ('step','micro','control','outcome','nbad'))
            if active and int(z['nbad']):
                frames.extend(traces[k,z['edit']])
            result.append(dict(**common,**z,active=active,ref=clean['outcome'],agrees=int(decoded)))
    write(tmp/'controls.tsv',controls)
    write(tmp/'pairs.tsv',result)
    if frames:write(tmp/'violations.tsv',frames)
    else:(tmp/'violations.tsv').write_bytes((('\t'.join(obs[0]))+'\n').encode())


def report(folder):
    ctr=read(folder/'controls.tsv')
    pairs=read(folder/'pairs.tsv')
    v=read(folder/'violations.tsv')
    assert len(ctr)==331 and len(pairs)==1324
    assert len({(x['case'],x['edit']) for x in pairs})==1324
    bycase={c['case']:c for c in ctr}
    assert len(bycase)==331
    for r in pairs:
        assert (r['active']=='1')==(int(bycase[r['case']]['h'+r['edit']])>0)
        assert (r['diff']!='NA')==(r['ref'] in ('A','R') and r['outcome'] in ('A','R'))
        assert r['active']=='1' or r['diff'] in ('same','NA')
    # Post hoc validation of the guard, endpoint and case matching.
    invalid=Counter((z['case'],z['edit']) for z in v if not re.fullmatch(r"_*(?:1{1,4}0)+_*",z['t2']))
    for r in pairs:
        assert int(r['nbad'])==invalid[r['case'],r['edit']]
        assert r['first'+r['edit']]==bycase[r['case']]['first'+r['edit']]
        if r['active']=='1':
            assert r['outcome']=='STUCK' and r['control'] in ('2','13','26') and r['read2']=='_'
    targets=[r for r in pairs if r['edit']=='17']
    unary=[]
    for name in ['v2experiment/unary/external','v3experiment/transfer']:
        unary.extend(x for x in read(ROOT/name/'pairs.tsv') if x['variant']=='erase_095')
    table={r['case']:r for r in unary}
    assert len(table)==len(unary)==331
    matched=[]
    for r in targets:
        u=table[r['case']]
        assert r['active']==u['active']
        matched.append(dict(panel=r['panel'],case=r['case'],active=r['active'],unary_status=u['status'],
                            unary_end=u['raw_end'],book_end=r['outcome'],book_state=r['control'],
                            book_bad=r['nbad'],book_read=r['read2'],book_fire=r['first17']))
    assert sum(int(x['active']) for x in matched)==298
    if folder!=HERE:write(folder/'matched.tsv',matched)
    else:assert read(HERE/'matched.tsv')==matched
    out={}
    for panel in panels:
        c=[x for x in ctr if x['panel']==panel]
        d=dict(clean=len(c),admitted=sum(x['agrees']=='1' for x in c),clean_violations=sum(int(x['nbad'])>0 for x in c),
               views=sum(int(x['views']) for x in c),clean_ends=dict(Counter(x['outcome'] for x in c)))
        for edit in EDITS:
            rows=[r for r in pairs if r['panel']==panel and r['edit']==edit and r['active']=='1' and r['agrees']=='1']
            ends=[r for r in rows if r['diff']!='NA']
            match=[r for r in ends if r['diff']=='same']
            hidden=[r['case'] for r in match if 0<int(r['bad'])<int(r['step'])]
            d[edit]=dict(active=len(rows),endpoints=dict(Counter(x['outcome'] for x in rows)),
                         stops=dict(Counter(x['control']+' / '+x['read2'] for x in rows)),
                         grammar_bad=sum(int(r['nbad'])>0 for r in rows),paired=len(ends),
                         paired_grammar_pass=sum(r['nbad']=='0' for r in ends),identical=len(match),
                         hidden=hidden)
        out[panel]=d
    return out


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--jar',type=Path)
    ap.add_argument('--rf',type=Path)
    ap.add_argument('--local',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    if not __debug__:sys.exit('Enable assertions')
    if args.jar:
        with TemporaryDirectory() as work:
            tmp=Path(work)
            regenerate(tmp,args.jar.resolve(),args.rf,args.local)
            stats=report(tmp)
            (tmp/'summary.json').write_bytes((json.dumps(stats,indent=2)+'\n').encode())
            for name in ['controls.tsv','pairs.tsv','violations.tsv','matched.tsv','summary.json']:
                if args.write:(HERE/name).write_bytes((tmp/name).read_bytes())
                assert read(HERE/name)==read(tmp/name) if name.endswith('.tsv') else json.loads((HERE/name).read_bytes())==stats
    stats=report(HERE)
    assert json.loads((HERE/'summary.json').read_bytes())==stats
    print(str(stats)[:2200])


if __name__=='__main__':main()
