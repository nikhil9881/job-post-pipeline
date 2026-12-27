import json
import time

from search import search

K = 5

with open("eval_set.json", encoding="utf-8") as f:
    cases = json.load(f)

hits = 0
rr_total = 0.0

for case in cases:
    results = search(case["question"], k=K)
    returned = [r[0] for r in results]  # source_file names, best first
    relevant = set(case["relevant"])

    rank = next((i for i, f in enumerate(returned, start=1) if f in relevant), None)
    hit = rank is not None
    hits += hit
    rr_total += (1 / rank) if rank else 0.0

    status = f"HIT  rank {rank}" if hit else "MISS"
    print(f"{status:<12} {case['question']}")
    if not hit:
        print(f"             wanted: {sorted(relevant)}")
        print(f"             got:    {returned}")
    time.sleep(0.7)

n = len(cases)
print("-" * 50)
print(f"Questions:        {n}")
print(f"Hit rate @ {K}:     {hits}/{n} = {hits / n:.0%}")
print(f"Mean reciprocal rank: {rr_total / n:.3f}")