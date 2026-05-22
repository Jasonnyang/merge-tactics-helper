from itertools import combinations
from collections import Counter

troops = {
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

names = list(troops.keys())
solutions = []

for team in combinations(names, 6):
    counts = Counter()
    for t in team:
        counts.update(troops[t])
    # Need exactly 6 distinct traits, each with count exactly 2
    if len(counts) == 6 and all(v == 2 for v in counts.values()):
        active_traits = tuple(sorted(counts.keys()))
        solutions.append((team, active_traits))

print(f"Total valid 6-troop teams activating 6 traits at 2-stack each: {len(solutions)}")
print()

# Group by trait-set for clearer browsing
from collections import defaultdict
by_traitset = defaultdict(list)
for team, traits in solutions:
    by_traitset[traits].append(team)

print(f"Distinct trait-set combinations: {len(by_traitset)}")
print()

# Print all solutions, grouped by trait set
for traits in sorted(by_traitset.keys()):
    teams = by_traitset[traits]
    print(f"Traits: {' + '.join(traits)}  ({len(teams)} team{'s' if len(teams)!=1 else ''})")
    for team in teams:
        print(f"  - {', '.join(team)}")
    print()
