#!/usr/bin/env python3
"""
Exhaustive verification: for a given 7th-troop trait pair, walk every single
C(26, 6) = 230,230 possible 6-troop combination, compute the trait counter
after adding the 7th's traits, and classify the outcome.

Goal: prove (or disprove) the claim that the chosen pair has 0 valid 7-trait
perfect teams.
"""
import sys
import random
from itertools import combinations
from collections import Counter

# Import the canonical data from mt.py
sys.path.insert(0, ".")
from mt import TROOPS, EXCLUDED_TRAITS

TRAIT_A = sys.argv[1] if len(sys.argv) > 1 else "Noble"
TRAIT_B = sys.argv[2] if len(sys.argv) > 2 else "Tank"

def main():
    troop_names = list(TROOPS.keys())
    total = 0
    bucket = Counter()
    passing = []

    for six in combinations(troop_names, 6):
        total += 1
        c = Counter()
        for t in six:
            c.update(TROOPS[t])
        c[TRAIT_A] += 1
        c[TRAIT_B] += 1

        # Classify
        if not EXCLUDED_TRAITS.isdisjoint(c.keys()):
            bucket["activates_Goblin"] += 1
            continue
        if len(c) != 7:
            bucket[f"wrong_distinct_trait_count_{len(c)}"] += 1
            continue
        counts = sorted(c.values())
        if counts != [2] * 7:
            # describe which counts appear
            sig = "+".join(str(v) for v in counts)
            bucket[f"counts_{sig}"] += 1
            continue
        # Made it through — this is a valid team!
        passing.append((six, tuple(sorted(c.keys()))))
        bucket["VALID"] += 1

    print(f"Pair under test: 7th troop has traits ({TRAIT_A}, {TRAIT_B})")
    print(f"Existing roster troop with these traits? ", end="")
    matches = [n for n, tr in TROOPS.items() if frozenset(tr) == {TRAIT_A, TRAIT_B}]
    print(matches[0] if matches else "(none)")
    print()
    print(f"Enumerated {total:,} six-troop combinations.")
    print()
    print(f"Outcomes:")
    # Sort buckets by descending count
    for k, v in sorted(bucket.items(), key=lambda kv: -kv[1]):
        print(f"  {v:>7,}  {k}")
    print()
    print(f"VALID teams: {len(passing)}")
    if passing:
        print()
        for six, traits in passing[:20]:
            print(f"  traits: {' + '.join(traits)}")
            print(f"  six:    {', '.join(six)}")
            print()
    else:
        print("(none — pair is genuinely impossible)")


if __name__ == "__main__":
    main()
