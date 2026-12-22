"""Reproduce experiments, the decomposition by edit size, and the tests."""
import subprocess
import sys
from pathlib import Path
from matched import budgeted
from repair import count, split


def breakdown():
    totals = []
    for inherited in (False, True):
        counts = [0, 0, 0]
        for seed in range(100, 200):
            train, val, test, _ = split(seed)
            policy = budgeted(train, val, seed, inherited)
            for edit in policy:
                counts[min(edit.bit_count(), 3) - 1] += count(test, (edit,))
        totals.append(counts)
    print("Edit size    Fixed    Loop    Difference")
    for label, fixed, loop in zip(("1", "2", "3+", "Total"),
                                  *(v + [sum(v)] for v in totals)):
        print(f"{label:9} {fixed:8} {loop:7} {loop-fixed:+10}")
    return totals


if __name__ == "__main__":
    for step in (["repair.py"], ["matched.py"], ["analyse.py"]):
        print("Running", *step, flush=True)
        subprocess.run([sys.executable, *step], cwd=Path(__file__).resolve().parent,
                       check=True)
    breakdown()
    print("Checking policy transitions...", flush=True)
    subprocess.run([sys.executable, "-m", "unittest", "-v"],
                   cwd=Path(__file__).resolve().parent, check=True)
    print("All experiments and tests completed.")
