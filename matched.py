"""Independent seeds. Exact same number of table queries in both arms."""
import csv
import random
from statistics import mean, stdev
from repair import BASE, OUT, split, solves, count


def budgeted(train, val, seed, inherited):
    rng = random.Random(seed + 2000)
    p = BASE
    for _ in range(10):
        pool = sorted({a ^ b for a in (p if inherited else BASE) for b in BASE}
                      - set(p) - {0})
        # At most 6 of the 15 two-bit edits are occupied in the fixed arm.
        candidates = rng.sample(pool, 9)
        def full(data, policy):
            return [any([solves(t,e) for e in policy]) for t in data]
        covered = full(train, p)
        hits = {e: sum(solves(t,e) and not ok for t,ok in zip(train,covered))
                for e in candidates}
        best = min(candidates,key=lambda e:(-hits[e],e))
        options = [p]+[p[:i]+(best,)+p[i+1:] for i in range(6)]
        p = max(options,key=lambda q:sum(full(val,q)))
    return p


if __name__ == '__main__':
    results = []
    for seed in range(100,200):
        train,val,test,shift = split(seed)
        a,b = [budgeted(train,val,seed,flag) for flag in (False,True)]
        results.append([seed,count(test,a),count(test,b),count(shift,a),count(shift,b)])
    with (OUT/'matched.csv').open('w',newline='') as f:
        w = csv.writer(f)
        w.writerow(['seed','fixed','loop','shift_fixed','shift_loop'])
        w.writerows(results)
    for k in (1,3):
        a,b = [[r[j]*100/144 for r in results] for j in (k,k+1)]
        d = [y-x for x,y in zip(a,b)]
        print(mean(a),mean(b),mean(d),stdev(d),sum(x>0 for x in d),sum(x==0 for x in d))
