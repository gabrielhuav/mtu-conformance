"""Symbolic extension of the historical 0^n proof. Python 3.12, assertions required."""
import argparse
import csv
from pathlib import Path
import sys
from urllib.request import urlopen
from itertools import product

HERE = Path(__file__).resolve().parent
COURSE = HERE.parents[1] / "research-audit/course"
sys.path.insert(0, str(COURSE))
import zeros as z
from zeros import Tape, PathCheck, PREFIX, encode

# A symbolic atom is a whole, arbitrary finite binary string, in one orientation.
# The paired self-loops below are identical except for the current bit. A scan
# therefore consumes the atom in one orientation and pushes its reverse.
def scan(u, zero, one, name, reverse=False):
    bits = [z.RULES[x] for x in (zero, one)]
    assert all(a == b == u.q != 20 for a, _, _, _, b in bits)
    assert bits[0][3] == bits[1][3]
    src_atom = ('rev' if reverse else 'fwd', name)
    dst_atom = ('fwd' if reverse else 'rev', name)
    reads = 0
    for j, tape in enumerate(u.tapes):
        r, w, d = [''.join(row[i][j] for row in bits) for i in (1,2,3)]
        if d=='SS':
            assert r==w
            if r!='~~':
                assert r=='__'
                tape.ordinary('_','_','S')
            continue
        assert d in ('LL','RR')
        src,dst=tape.face(d[0])
        if r=='01':
            assert src.pop(0)==src_atom
            reads+=1
        else:
            assert r in ('~~','__') and not src
        if w=='01':
            z.push(dst,dst_atom)
        else:
            assert w=='__' and not dst
    assert reads==1
    u.cost[name]+=1


def initialize():
    data=[('fwd','L')]
    inp=list(PREFIX)+data
    u=PathCheck(0,[Tape([],inp)]+[Tape([],[]) for _ in range(3)])
    for c in PREFIX:
        u.step({(0,'0'):60,(0,'1'):88,(1,'0'):89,(1,'1'):6,(3,'0'):42,(3,'1'):58}[u.q,c])
    scan(u,62,14,'L')
    u.step(70)
    scan(u,12,13,'L',True)
    for c in reversed(PREFIX):
        u.step(12 if c=='0' else 13)
    scan(u,47,50,'L',True)
    u.step(30,64,66)
    assert u.q==7
    for t,r in zip(u.tapes,(inp,data,['0'],[]),strict=True):
        t.expect([],r)
    assert u.cost==dict(constant=94,L=3)


def begin(state,left,right):
    t1=list(PREFIX)+['opaque']
    return PathCheck(7,[Tape([],t1),Tape(left,right),
                         Tape([] if state==1 else ['_','beta'],['0']*state),Tape([],[])])


def reject(which):
    if which=='q3':
        u=begin(3,['1','0','0','1','0',('10','p')],['0',('fwd','r')])
        u.step(86,63,59,9,8,9,8,9,8,59,9,8,59,9,41,87,18,67,26,76,86,86,63,
               59,9,8,9,8,9,8,59,9,8,59,9,41,87,18,67,67,26,76,86,86,63)
    else:
        u=begin(1,[],[] if which=='empty' else ['0','0',('fwd','r')])
        u.step(86,81)
        if which=='empty':u.step(84,2)
        else:u.step(7,24,48,48,2)
        u.step(59,9,8,9,8,59,9,8,59,9,41,87,18,26,76,86,23,
               59,9,8,9,8,9,8,59,9,8,59,9,41,87,18,26,76,86,23)
    u.step(59,9,8,59,9,8,59,9,8,59,59,9,8,59,9,41,43)
    assert u.q==12 and not any(r[0]==12 for r in z.RULES.values())
    assert u.cost==dict(constant={'empty':57,'one':60,'q3':62}[which])


def move(first,one,last):
    # i=0 if first, else p+1 previous zero symbols. One is reachable only in q2.
    assert not (first and one)
    left=[] if first else ['1','0',('10','p')]
    block=['0']*(1+int(one))
    right=block+([] if last else ['1','0',('fwd','r')])
    u=begin(1 if first else 2,left,right)
    if first:u.step(86,81)
    else:u.step(86,63,59,9,8,9,8,9,8,59,9,8,59,9,41,87,18,67,26,76,86,86,81)
    if one:u.step(7,24,48,48,1,59,9,8,9,8,59,9,8,59,9,41,87,18,67,26,76,86,86,81)
    u.step(*([7]*len(block)),5 if last else 19,*([49]*len(block)),79 if first else 68)
    if not first:
        u.step(51)
        u.loop('p',52,51)
    u.step(78)
    if not first:
        u.loop('p',21,11)
        u.step(21)
    u.step(22,*([20]*len(block)),*([37]*len(block)))
    if last:u.step(4)
    else:
        u.step(44,21)
        scan(u,21,11,'r')
    u.step(55)
    if not last:
        scan(u,3,45,'r',True)
        u.step(3,46)
    u.step(*([3]*len(block)),46)
    if not first:
        u.step(3)
        u.loop('p',45,3)
    u.step(35)
    if not last:
        scan(u,31,75,'r',True)
        u.step(31,75)
    u.step(*([31]*len(block)),82)
    if not first:
        u.step(31)
        u.loop('p',75,31)
    u.step(10)
    if first:u.step(83)
    else:
        u.step(29)
        u.loop('p',40,39)
        u.step(77)
    if not first:
        u.loop('p',69,71)
        u.step(69)
    u.step(33,*([69]*len(block)))
    if not last:
        u.step(71,69)
        scan(u,69,71,'r')
    u.step(34,25,56,32,32)
    if one:u.step(32)
    u.step(28,73,57)
    assert u.q==18
    u.tapes[1].expect(left,right)
    u.tapes[3].expect([],[])
    u.step(*([36]*len(block)))
    if last:
        u.step(72)
        assert u.q==20
    else:
        u.step(61)
        for c in reversed(PREFIX[:11 if first else (42 if one else 25)]):
            u.step(16 if c=='0' else 15)
        u.step(65,18,67)
        if one:u.step(67)
        u.step(26,76)
        assert u.q==7
        u.tapes[0].expect([],list(PREFIX)+['opaque'])
        u.tapes[1].expect(['1']+block+left,['0',('fwd','r')])
        u.tapes[2].expect([] if first else ['_','0','_','beta'],['0']*(2+int(one)))
        u.tapes[3].expect([],[])
    return dict(u.cost)


def prediction(w):
    if not w:return 'R',151
    size=lambda y: 2*len(y)+y.count('1')-1
    if w[0]=='1':return 'R',154+3*size(w)
    k=len(w)-len(w.lstrip('0'))
    if k==len(w):return 'A',128 if k==1 else 10*k*k+71*k+33
    cost=10*k*k+95*k+150
    tail=w[k+1:]
    if not tail:return 'A',cost
    return 'R',cost+109+(4*k+7)*(1+size(tail))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--original',type=Path)
    args=p.parse_args()
    if not __debug__:raise RuntimeError('Run without -O')
    raw=args.original.read_bytes() if args.original else urlopen(z.ORIGINAL,timeout=30).read()
    z.RULES=z.parse(raw)
    assert not any(r[0]==20 for r in z.RULES.values())
    initialize()
    for case in ('empty','one','q3'):reject(case)
    for first,one,last,cost in [
        (True,False,True,31),(True,False,False,54),
        (False,False,True,58),(False,False,False,95),
        (False,True,True,91),(False,True,False,146)]:
        expected={'constant':cost}
        if not first:expected['p']=12
        if not last:expected['r']=4
        assert move(first,one,last)==expected
    with (COURSE/'cases.tsv').open(encoding='utf8') as f:
        old={x['word']:x for x in csv.DictReader(f,delimiter='\t')}
    run=z.xml_interpreter(raw)
    count=0
    for m in range(11):
        for chars in product('01',repeat=m):
            w=''.join(chars)
            verdict,cost=prediction(w)
            result=run(encode(w))
            assert (result[0],int(result[-1]))==(verdict,cost), (w,result,cost)
            if m<=8:
                row=old.pop(w or 'lambda')
                assert (row['historical'],int(row['historical_micro']))==(verdict,cost)
            count+=1
    assert not old and count==2047
    print("PASS. 10 symbolic paths, 2047 XML verdicts and costs, 511 archived JFLAP records.")


if __name__=='__main__':main()
