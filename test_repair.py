import unittest
import repair as r


class Audit(unittest.TestCase):
    def test_semantics(self):
        self.assertEqual(len(set(r.TABLE)), 64)
        self.assertEqual(len(r.TABLE[0]), 128)
        self.assertEqual(sum(r.TABLE[0]), 1)
        self.assertEqual(sum(r.TABLE[63]), 127)

    def test_disjoint(self):
        for seed in range(30):
            train, val, test, shift = r.split(seed)
            self.assertEqual(list(map(len, (train,val,test,shift))), [144,96,144,144])
            groups = [{x for x,y in d} for d in (train,val,test)]
            self.assertEqual(sum(map(len,groups)), len(set.union(*groups)))
            for d in (train,val,test,shift):
                self.assertEqual(len(set(d)),len(d))

    def test_transitions(self):
        for seed in range(30):
            train, val, *_ = r.split(seed)
            for mode in ('fixed','random','loop','memory'):
                history, trace = r.evolve(train,val,mode,seed)
                for before, after, t in zip(history,history[1:],trace):
                    a,b = t['parents']
                    self.assertIn(a,r.BASE if mode=='fixed' else before)
                    self.assertIn(b,r.BASE)
                    self.assertEqual(a ^ b,t['candidate'])
                    self.assertEqual(len(set(after)),6)
                    self.assertEqual(r.count(val,after),max([r.count(val,before)]+t['scores']))
                    self.assertEqual(before != after,t['accepted'])
                    if mode=='fixed':
                        self.assertLessEqual(max(x.bit_count() for x in after),2)

    def test_lineage_and_rejection(self):
        train,val,*_ = r.split(0)
        h,t = r.evolve(train,val,'loop',0)
        self.assertEqual([v['candidate'] for v in t[:5]], [3,7,15,31,63])
        self.assertEqual(h[4],h[-1])
        _,m = r.evolve(train,val,'memory',0)
        self.assertNotEqual(m[4]['candidate'],m[5]['candidate'])


if __name__ == '__main__':
    unittest.main()
