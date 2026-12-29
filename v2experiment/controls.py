"""Designed falsification controls, not observations in the held-out cohort."""
from pathlib import Path
from tempfile import TemporaryDirectory
import os, subprocess, csv, hashlib, sys, io
import xml.etree.ElementTree as ET
from replication.study_external import variants, MODEL_HASH
from replication.programs import reference
from tools.machine import Machine

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
JAR_SHA='a22c095ddc56b18163e8ebeeef165b3a04cb570f35eb46b96105166e06c99406'


def machines():
    yield "count", Machine(("a","b","h"),"a",("h",),(
        ("a","0","B","S","h"),("a","B","B","S","b"),("b","B","B","S","h")))
    yield "history", Machine(("a","b","c","h"),"a",("h",),(
        ("a","0","B","L","b"),("a","B","B","R","c"),
        ("b","B","B","R","h"),("c","B","B","L","h")))
    yield "interior", Machine(("a","b","h"),"a",("h",),(
        ("a","0","0","S","b"),("a","B","1","S","b"),
        ("b","0","B","S","h"),("b","1","B","S","h")))
    for d in 'LRS':
        yield 'log_'+d,Machine(('a','h'),'a',('h',),(('a','B','B',d,'h'),))


def trial(jar,tmp):
    base=ROOT/'model/mtu.jff'
    assert hashlib.sha256(jar.read_bytes()).hexdigest()==JAR_SHA
    assert hashlib.sha256(base.read_bytes()).hexdigest()==MODEL_HASH
    subprocess.run(['javac','-encoding','UTF-8','-cp',str(jar),'-d',str(tmp),
                    str(ROOT/'tools/TraceJflap.java'),str(ROOT/'replication/coverage/Coverage.java'),
                    str(HERE/'prototype/Observe.java')],check=True)
    choices=tmp/'choices'
    choices.mkdir()
    assert 'read_0B_BACK' in variants(tmp/'edits')
    (choices/'clean.jff').write_bytes(base.read_bytes())
    (choices/'guard.jff').write_bytes((tmp/'edits/read_0B_BACK.jff').read_bytes())
    tree=ET.parse(base)
    phases={s.get('id'):s.get('name') for s in tree.findall('.//state')}
    for tr in tree.findall('.//transition'):
        if phases[tr.findtext('from')]!='MOVE':continue
        field=tr.find("write[@tape='4']")
        original=field.text
        for d in 'LRS':
            if d==original: continue
            field.text=d
            tree.write(choices/f'log_{original}_{d}.jff',encoding='utf8',xml_declaration=True)
        field.text=original
    assert len(list(choices.glob('*.jff')))==8
    ms=dict(machines())
    (tmp/'cases.tsv').write_text('id\tinput\n'+''.join(f"{k}\t{v.encode('')}\n" for k,v in ms.items()),
                                 encoding='utf8')
    subprocess.run(['java','-Djava.awt.headless=true','-Dmtu.steps=64','-cp',
                    os.pathsep.join([str(tmp),str(jar)]),'Observe',str(choices),str(tmp/'cases.tsv'),
                    str(tmp/'log')],check=True)
    completed={}
    records=[]
    for line in (tmp/'log').read_text(encoding='utf8').splitlines():
        tag,*fields=line.split('\t')
        if tag=='V':
            records.append(fields)
        else:
            assert tag=='R'
            v,k,status,steps,micro,phase,checks,mismatch,incident=fields
            assert (k,v) not in completed
            if v.startswith('log_') and any(v[4] in r[5] for r in completed[k,'clean'][0]):
                assert status=='INVALID' and 'Physical head disagrees with T4' in incident
            else:
                assert status=='A' and incident==''
            completed[k,v]=(records,status,steps,micro,incident)
            records=[]
    assert len(completed)==48
    buf=io.StringIO(newline='')
    out=csv.writer(buf,delimiter='\t',lineterminator='\n')
    out.writerow('case edit step phase state head data moves micro result incident'.split())
    for k,m in ms.items():
        c=completed[k,'clean'][0]
        assert [tuple(r[:6]) for r in c]==list(reference(m,'',64))
        if not k.startswith('log_'):
            g=completed[k,'guard'][0]
            assert c[-1][1:5]==g[-1][1:5]
            assert (c[-1][0]!=g[-1][0])==(k=='count')
            assert (c[-1][5]!=g[-1][5])==(k!='interior')
            if k=='interior':
                assert c[1][4]!=g[1][4] and c[-1][:6]==g[-1][:6]
        for (key,edit),(trace,status,n,micro,incident) in sorted(completed.items()):
            if key!=k:continue
            if edit.startswith('log_') and k!=edit[:5]:continue
            if edit=='guard' and k.startswith('log_'):continue
            for row in trace:
                out.writerow([k,edit,*row,status,'-'])
            if incident:
                out.writerow([k,edit,n,'INVALID','-','-','-','-',micro,status,incident])
    return buf.getvalue().encode()


if __name__=='__main__':
    if not __debug__:sys.exit('Enable assertions')
    with TemporaryDirectory() as d:
        data=trial(Path(sys.argv[1]).resolve(),Path(d))
    dest=HERE/'controls.tsv'
    if '--write' in sys.argv: dest.write_bytes(data)
    assert data==dest.read_bytes()
    print('Three separations, six inconsistent-log controls, 48 runs verified.')
