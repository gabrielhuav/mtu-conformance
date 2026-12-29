"""Independent row-level invariants of the transducer panel, using Python 3.12."""
from collections import Counter
from itertools import product
from unittest import TestCase
from v3experiment.transfer.study import HERE, ARCHIVE, read_table


def load(*files):
    return [r for f in files for r in read_table(HERE/f)]


def key(r):
    return r['case'],r['variant']


class TransferTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.clean={x['case']:x for x in load('clean.tsv')}
        cls.pairs=load('pairs.tsv','extra.tsv')
        cls.end={key(r):r for r in load('physical.tsv','comparisons.tsv')}
        cls.active=[x for x in cls.pairs if x['active']=='1']
        cls.terminal={key(x):x for x in cls.active if x['raw_end'] in ('A','R') and x['ref_end'] in ('A','R')}

    def test_cartesian_product(self):
        ops={x['variant'] for x in read_table(ARCHIVE/'edits.tsv')}
        self.assertEqual((len(ops),len(self.clean),len(self.pairs)),(50,127,6350))
        self.assertEqual(set(product(self.clean,ops)),set(map(key,self.pairs)))
        self.assertEqual(len(self.active),5022)
        self.assertEqual(len({r['variant'] for r in self.active}),44)

    def test_clean(self):
        self.assertTrue(all(c['admitted']=='1' and c['ref']==c['prototype']==c['rico'] and
                            c['grammar_bad']=='0' and int(c['steps'])+1==int(c['inspected'])
                            for c in self.clean.values()))
        self.assertEqual([k for k,x in self.clean.items() if x['ref']=='BOUND'],['dup_1111'])
        self.assertTrue(all(x['ref_end']==self.clean[x['case']]['ref'] for x in self.pairs))
        self.assertEqual(sum(x['ref_end']=='BOUND' for x in self.active),34)

    def test_two_decisions(self):
        self.assertEqual(len(self.terminal),2276)
        self.assertEqual(set(self.end),{k for k,x in self.terminal.items() if x['ref_end']==x['raw_end']})
        for k,z in self.end.items():
            c,x=self.clean[k[0]],self.terminal[k]
            self.assertEqual(z['micro']=='1',c['micro']==x['micro'])
            self.assertEqual(z['steps']=='1',c['steps']==x['u_steps'])
            self.assertTrue(all(v in ('0','1') for f,v in z.items() if f not in ('case','variant')))
            self.assertEqual(z['micro']==z['T2']=='1',all(v=='1' for f,v in z.items() if f not in ('case','variant')))

    def test_distinct_outputs_and_edits(self):
        unseen={k for k,x in self.end.items() if '0' not in [v for f,v in x.items() if f not in ('case','variant')]}
        self.assertEqual(unseen,{k for k in self.terminal if k[1]=='erase_095'})
        self.assertEqual(len(unseen),117)
        self.assertEqual(len({self.terminal[k]['program'] for k in unseen}),6)
        self.assertEqual(len({k[1] for k in self.terminal.keys()-unseen}),29)
        for k in unseen:
            z=self.terminal[k]
            self.assertTrue(0<int(z['first_bad'])<int(z['u_steps']))
            self.assertEqual(z['first_bad'],z['invalid_step'])
            self.assertEqual(z['reason'],'Cinta Rico')
        self.assertEqual(Counter(x['raw_end'] for x in self.active if x['variant']=='erase_095'),{'A':117,'BOUND':1})

    def test_eligibility(self):
        ok=[r for r in self.active if r['status']=='complete']
        self.assertEqual((len(ok),len({r['variant'] for r in ok})),(504,11))
        self.assertTrue(all(r['A']=='1' and r['grammar_bad']=='0' for r in ok))
        self.assertEqual(Counter((x['program'],x['variant'],x['first']) for x in ok if x['FC']=='0'),
                         {('del','erase_007','0'):2})
        self.assertTrue(all(x['status']=='INVALID' for x in self.pairs if int(x['grammar_bad'])))

    def test_targeted_grammar_replay(self):
        # Independent split-based grammar audit using literal unary tape snapshots.
        frames={}
        for f in load('snapshots.tsv'):
            index,s=f['T2'].split(':')
            tokens=s.strip('_').split('1')
            valid=all(a in ('0','00','000','0000') for a in tokens)
            frame=frames.setdefault(key(f),[])
            self.assertEqual(int(f['step']),len(frame))
            frame.append(valid)
        self.assertEqual(sum(len(frames[k,'clean']) for k in self.clean),1699)
        self.assertTrue(all(all(frames[k,'clean']) for k in self.clean))
        for r in load('pairs.tsv'):
            trace=frames.get(key(r),[])
            self.assertEqual(len(trace),int(r['inspected']))
            self.assertEqual(trace.count(False),int(r['grammar_bad']))
            self.assertEqual(str(trace.index(False)) if False in trace else 'NA',r['first_bad'])

    def test_additional_challenge(self):
        subset=load('comparisons.tsv')
        self.assertEqual(Counter((x['micro'],x['T2']) for x in subset),
                         {('0','0'):509,('0','1'):85,('1','0'):10})
        self.assertEqual(sum(r['active']=='1' and r['raw_D']=='1' for r in load('extra.tsv')),1509)
