from itertools import combinations
from collections import Counter, defaultdict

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

solutions = []
for team in combinations(troops.keys(), 6):
    counts = Counter()
    for t in team:
        counts.update(troops[t])
    if len(counts) == 6 and all(v == 2 for v in counts.values()):
        solutions.append((team, tuple(sorted(counts.keys()))))

by_traitset = defaultdict(list)
for team, traits in solutions:
    by_traitset[traits].append(team)

troop_freq = Counter()
trait_freq = Counter()
for team, traits in solutions:
    for t in team:
        troop_freq[t] += 1
    for tr in traits:
        trait_freq[tr] += 1

lines = []
W = lines.append

W("# Merge Tactics — All 6-Troop Teams Activating 6 Traits at 2-stack Each")
W("")
W(f"**Total valid teams:** {len(solutions)}  ")
W(f"**Distinct trait-set combinations:** {len(by_traitset)}")
W("")
W("With 6 troops × 2 traits = 12 trait slots, activating 6 different traits at ≥2-stack ")
W("forces *every* trait to land at exactly 2 — no inactive traits, no wasted slots. ")
W("These are the only team shapes that achieve that.")
W("")
W("## Troop appearance frequency")
W("")
W("How often each troop shows up across the 113 valid teams — a rough \"flexibility\" score.")
W("")
W("| Troop | Teams |")
W("|---|---|")
for t, c in troop_freq.most_common():
    W(f"| {t} | {c} |")
# Troops that never appear
unused = [t for t in troops if t not in troop_freq]
for t in unused:
    W(f"| {t} | 0 |")
W("")

W("## Trait appearance frequency (across the 95 distinct trait-sets)")
W("")
W("| Trait | Sets it appears in |")
W("|---|---|")
for tr, c in trait_freq.most_common():
    # count distinct trait sets that contain this trait
    sets_with = sum(1 for ts in by_traitset if tr in ts)
    W(f"| {tr} | {sets_with} |")
W("")

W("## Trait-sets with multiple team options")
W("")
W("These trait combinations can be assembled multiple different ways — the most")
W("schema-flexible builds.")
W("")
multi = sorted(((ts, teams) for ts, teams in by_traitset.items() if len(teams) > 1),
               key=lambda x: (-len(x[1]), x[0]))
for ts, teams in multi:
    W(f"### {' + '.join(ts)}  ({len(teams)} teams)")
    for team in teams:
        W(f"- {', '.join(team)}")
    W("")

W("## Full enumeration (all 113 teams, grouped by trait-set)")
W("")
for ts in sorted(by_traitset.keys()):
    teams = by_traitset[ts]
    W(f"**{' + '.join(ts)}**" + (f" — {len(teams)} teams" if len(teams) > 1 else ""))
    for team in teams:
        W(f"- {', '.join(team)}")
    W("")

with open("merge_tactics_perfect_teams.md", "w") as f:
    f.write("\n".join(lines))

print(f"Wrote merge_tactics_perfect_teams.md ({len(lines)} lines)")
print(f"Teams: {len(solutions)}, distinct trait-sets: {len(by_traitset)}")
print(f"Troops never in a perfect team: {unused if unused else 'none'}")
