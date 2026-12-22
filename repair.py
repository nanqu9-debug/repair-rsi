"""Finite, auditable Harness evolution. Python 3.10+, no packages."""
import csv
import json
import random
from pathlib import Path
from itertools import product
from collections import Counter
from statistics import mean, stdev

BASE = (1, 2, 4, 8, 16, 32)
HOT = (1, 2, 4, 8, 16, 32, 3, 12, 48, 7, 56, 15, 60, 31, 63)
WEIGHTS = (8, 7, 6, 5, 4, 3, 16, 12, 10, 15, 10, 13, 6, 9, 8)
OUT = Path('results')


def evaluate(code, bits):
    value = bits[0]
    for j, x in enumerate(bits[1:]):
        value = (value | x) if code & (1 << j) else (value & x)
    return value


TABLE = tuple(tuple(evaluate(c, x) for x in product((0, 1), repeat=7))
              for c in range(64))


def sample(starts, rng, shift=False):
    tasks = []
    for start in starts:
        possible = list(range(1, 64))
        weights = [dict(zip(HOT, WEIGHTS)).get(i, 0.1) for i in possible]
        for _ in range(6):
            mask = rng.choices(possible, None if shift else weights)[0]
            weights.pop(possible.index(mask))
            possible.remove(mask)
            # Only the buggy program and the required behavior leave the generator.
            tasks.append((start, TABLE[start ^ mask]))
    return tasks


def split(seed):
    rng = random.Random(seed)
    starts = list(range(64))
    rng.shuffle(starts)
    return (sample(starts[:24], rng), sample(starts[24:40], rng),
            sample(starts[40:], rng), sample(starts[40:], rng, True))


def solves(task, edit):
    start, expected = task
    return TABLE[start ^ edit] == expected


def failed(tasks, policy):
    return [t for t in tasks if not any(solves(t, e) for e in policy)]


def count(tasks, policy):
    return len(tasks) - len(failed(tasks, policy))


def evolve(train, val, mode, seed):
    policy = BASE
    history = [policy]
    trace = []
    rng = random.Random(9000 + seed)
    rejected = set()
    for step in range(1, 11):
        misses = failed(train, policy)
        parents = BASE if mode == 'fixed' else policy
        paths = {}
        for a, b in product(parents, BASE):
            if a ^ b and a ^ b not in policy and a ^ b not in rejected:
                paths.setdefault(a ^ b, (a, b))
        hits = {e: sum(solves(t, e) for t in misses) for e in paths}
        if mode == 'random':
            proposal = rng.choice(sorted(paths))
        else:
            proposal = min(paths, key=lambda e: (-hits[e], e))
        options = [policy[:j] + (proposal,) + policy[j+1:] for j in range(6)]
        scores = [count(val, p) for p in options]
        j = scores.index(max(scores))
        old = count(val, policy)
        accept = scores[j] > old
        example = next((s for s, y in misses if solves((s, y), proposal)), None)
        trace.append(dict(step=step, before=policy, misses=len(misses),
                          witness_start=example, parents=paths[proposal],
                          candidate=proposal, hits=hits, scores=scores,
                          old=old, accepted=accept, slot=j))
        if accept:
            policy = options[j]
            rejected.clear()
        elif mode == "memory":
            rejected.add(proposal)
        history.append(policy)
    return history, trace


def run():
    OUT.mkdir(exist_ok=True)
    rows, logs = [], {}
    for seed in range(30):
        train, val, test, shift = split(seed)
        counts = Counter({m: count(train, (m,)) for m in range(1, 64)})
        direct = tuple(sorted(counts, key=lambda m: (-counts[m], m))[:6])
        runs = {'frozen': ([BASE], []), 'direct': ([direct], [])}
        for mode in ('fixed', 'random', 'loop', 'memory'):
            runs[mode] = evolve(train, val, mode, seed)
        for mode, (history, trace) in runs.items():
            logs[f'{seed}/{mode}'] = trace
            for step, policy in enumerate(history):
                rows.append([seed, mode, step, ' '.join(map(str, policy)),
                             *(count(d, policy) for d in (train, val, test, shift))])
    with (OUT/'scores.csv').open('w', newline='', encoding='utf8') as f:
        w = csv.writer(f)
        w.writerow('seed mode step policy train val test shift'.split())
        w.writerows(rows)
    (OUT/'trace.json').write_bytes(json.dumps(logs, indent=1).encode())
    for mode in runs:
        final = [r for r in rows if r[1] == mode and r[2] == len(runs[mode][0])-1]
        print(mode, *[f'{mean(v):.2f} ({stdev(v):.2f})' for v in
                      ([100*r[k]/n for r in final] for k,n in enumerate((144,96,144,144),4))])


if __name__ == '__main__':
    run()

