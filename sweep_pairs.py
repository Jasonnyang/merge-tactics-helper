from itertools import combinations
from collections import Counter

TROOPS = {
    "Goblins":           ("Goblin",    "Assassin"),
    "Goblin Demolisher": ("Goblin",    "Warrior"),
    "Bandit":            ("Ace",       "Assassin"),
    "Prince":            ("Noble",     "Warrior"),
    "Golden Knight":     ("Noble",     "Assassin"),
    "Royal Ghost":       ("Assassin",  "Undead"),
    "Musketeer":         ("Marksman",  "Noble"),
    "Princess":          ("Noble",     "Hinder"),
    "Knight":            ("Tank",      "Noble"),
    "Goblin Machine":    ("Superstar", "Goblin"),
    "Valkyrie":          ("Tank",      "Clan"),
    "Barbarians":        ("Clan",      "Warrior"),
    "Archer Queen":      ("Clan",      "Superstar"),
    "Archers":           ("Marksman",  "Clan"),
    "Dart Goblin":       ("Goblin",    "Marksman"),
    "Giant":             ("Superstar", "Titan"),
    "Royal Giant":       ("Titan",     "Marksman"),
    "Monk":              ("Tank",      "Ace"),
    "P.E.K.K.A":         ("Superstar", "Ace"),
    "Witch":             ("Hinder",    "Undead"),
    "Executioner":       ("Ace",       "Hinder"),
    "Skeleton King":     ("Undead",    "Warrior"),
    "Giant Skeleton":    ("Tank",      "Undead"),
    "Baby Dragon":       ("Dragon",    "Fire"),
    "Skeleton Dragons":  ("Undead",    "Dragon"),
    "Wizard":            ("Hinder",    "Fire"),
}

ALL_TRAITS = sorted({tr for pair in TROOPS.values() for tr in pair})

# Precompute all 6-troop traits-Counter once
sixes = []
for six in combinations(TROOPS.keys(), 6):
    c = Counter()
    for t in six:
        c.update(TROOPS[t])
    sixes.append((six, c))

print(f"Sweeping {len(ALL_TRAITS)*(len(ALL_TRAITS)-1)//2} unordered trait pairs across {len(sixes)} 6-troop combos...")
print()

results = {}
for a, b in combinations(ALL_TRAITS, 2):
    n = 0
    for six, c in sixes:
        # virtual 7th adds 1 to each of a, b
        # need: after adding, exactly 7 keys all at 2
        # equivalent: c has 5 traits at 2 + {a,b} each at 1, no other traits
        if c.get(a, 0) != 1 or c.get(b, 0) != 1:
            continue
        if len(c) != 7:  # the 6 troops must touch exactly 7 distinct traits
            continue
        # all other 5 must be at 2
        ok = True
        for k, v in c.items():
            if k in (a, b):
                continue
            if v != 2:
                ok = False
                break
        if ok:
            n += 1
    results[(a, b)] = n

with_solutions = [(p, n) for p, n in results.items() if n > 0]
without = [p for p, n in results.items() if n == 0]

print(f"Trait pairs with at least one valid team: {len(with_solutions)} / {len(results)}")
print()
print("Pairs WITH solutions (sorted by count):")
for (a, b), n in sorted(with_solutions, key=lambda x: -x[1]):
    print(f"  {a:10s} + {b:10s}  ->  {n} team{'s' if n!=1 else ''}")
print()
print(f"Pairs WITHOUT any solution ({len(without)}):")
for a, b in without:
    print(f"  {a} + {b}")
