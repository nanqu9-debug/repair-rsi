import csv
import json
from statistics import mean, stdev
from repair import OUT

with (OUT/'scores.csv').open() as f:
    data = list(csv.DictReader(f))
logs = json.loads((OUT/'trace.json').read_text())
for mode in ('fixed', 'random', 'loop', 'memory'):
    histories = [logs[f'{i}/{mode}'] for i in range(30)]
    print(mode, 'mean proposal checks', mean(sum(len(t['hits'])*t['misses'] for t in h) for h in histories),
          'accepted', mean(sum(t['accepted'] for t in h) for h in histories))
    series = [[int(r['test']) for r in data if r['mode']==mode and int(r['step'])==s] for s in range(11)]
    print('test %', [round(mean(v)*100/144,2) for v in series])
    print('regressions', sum(a>b for x,y in zip(series,series[1:]) for a,b in zip(x,y)))
for m,n in [('loop','fixed'),('memory','loop'),('loop','direct')]:
    def final(mode):
        return [int(r['test']) for r in data if r['mode']==mode and int(r['step'])==(0 if mode=='direct' else 10)]
    diffs = [(a-b)*100/144 for a,b in zip(final(m),final(n))]
    print(m,n, mean(diffs),stdev(diffs),sum(d>0 for d in diffs),sum(d==0 for d in diffs))
