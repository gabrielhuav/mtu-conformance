"""Select one input per previously unused external table before variant execution."""
from collections import Counter
import csv
import io
from pathlib import Path
import sys
from external_suite import source_text, canonical, replay, witnesses
from replication.programs import reference

HERE=Path(__file__).resolve().parent
S=64
LENGTHS=(1,2,4,8,16,32)


def selection():
    old=witnesses()
    seen=set()
    for i,line in enumerate(source_text(3).splitlines(),1):
        code,result,steps,marks=line.split()
        name=f"bb3_{i:04d}"
        if name in old or result!='Halt' or '---' in code:
            continue
        m=canonical(3,code)
        assert replay(m)==(int(steps),int(marks))
        assert m not in seen
        seen.add(m)
        candidates=[]
        for width in LENGTHS:
            w="1"*width
            ref=list(reference(m,w,S))
            n=int(ref[-1][0])
            if ref[-1][1]=="ACCEPT" and 8<=n<=S:
                candidates.append((n,w,ref))
        if candidates:
            n,w,ref=max(candidates,key=lambda a:(a[0],len(a[1])))
            yield (name,m,w,n,ref),i
    assert len(seen)==1017


def materialize():
    items=list(selection())
    assert len(items)==204 and len({v[1] for v,_ in items})==204
    f=io.StringIO(newline='')
    writer=csv.writer(f,delimiter='\t',lineterminator='\n')
    writer.writerow(['case','program','line','word','steps','ones','panel'])
    for (case,m,w,n,ref),line in items:
        writer.writerow([case,case,line,w,n,ref[-1][4].count(':1'),'long' if n>21 else 'short'])
    return f.getvalue().encode(),[a for a,_ in items]


def prepared():
    data,items=materialize()
    assert data==(HERE/'programs.tsv').read_bytes()
    yield from items


if __name__=='__main__':
    if not __debug__:sys.exit('Use assertions')
    b,cases=materialize()
    if '--write' in sys.argv:
        (HERE/'programs.tsv').write_bytes(b)
    assert list(prepared())==cases
    print(len(cases),Counter(len(a[2]) for a in cases),min(a[3] for a in cases),max(a[3] for a in cases))
