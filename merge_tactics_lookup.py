#!/usr/bin/env python3
"""
Interactive lookup: given one or two troops (comma-separated), list every
valid 6-troop "perfect" team (6 distinct active traits, each at exactly 2
stack) that includes them.
"""
from itertools import combinations
from collections import Counter, defaultdict
import sys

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


EXCLUDED_TRAITS = {"Goblin"}  # Goblin trait is considered useless; skip teams that activate it


def compute_perfect_teams():
    """Return list of (team_tuple, sorted_trait_tuple) for every valid team."""
    out = []
    for team in combinations(TROOPS.keys(), 6):
        c = Counter()
        for t in team:
            c.update(TROOPS[t])
        if len(c) == 6 and all(v == 2 for v in c.values()):
            if EXCLUDED_TRAITS.isdisjoint(c.keys()):
                out.append((team, tuple(sorted(c.keys()))))
    return out


def _norm(s):
    """Lowercase and drop non-alphanumeric characters so 'pekka' matches 'P.E.K.K.A'."""
    return "".join(ch for ch in s.lower() if ch.isalnum())


def resolve_troop(query, names):
    """Match user input to a troop name. Case-insensitive, punctuation-insensitive, unique substring."""
    q = _norm(query)
    if not q:
        return None, "empty input"
    normed = {n: _norm(n) for n in names}
    # Exact normalized match
    for n, nn in normed.items():
        if nn == q:
            return n, None
    # Substring match on normalized form
    hits = [n for n, nn in normed.items() if q in nn]
    if len(hits) == 1:
        return hits[0], None
    if len(hits) > 1:
        return None, f"ambiguous — matches: {', '.join(hits)}"
    return None, f"no troop matches '{query}'"


def resolve_query(raw, names):
    """Parse 'A, B' into a list of resolved troops. Returns (troops, error)."""
    parts = [p for p in (s.strip() for s in raw.split(",")) if p]
    if not parts:
        return None, "empty input"
    if len(parts) > 2:
        return None, "enter at most 2 troops (comma-separated)"
    resolved = []
    for p in parts:
        troop, err = resolve_troop(p, names)
        if err:
            return None, f"'{p}': {err}"
        resolved.append(troop)
    if len(resolved) == 2 and resolved[0] == resolved[1]:
        return None, "both entries resolved to the same troop"
    return resolved, None


def show_results(picks, all_teams):
    teams = [(team, traits) for team, traits in all_teams
             if all(p in team for p in picks)]

    label = " + ".join(f"{p} ({'/'.join(TROOPS[p])})" for p in picks)
    print()
    print(label)

    if not teams:
        if len(picks) == 2:
            print("These two troops never appear together in a perfect team.\n")
        else:
            print("Appears in 0 perfect teams.\n")
        return

    by_traits = defaultdict(list)
    for team, traits in teams:
        by_traits[traits].append(team)

    print(f"Found in {len(teams)} perfect teams across {len(by_traits)} distinct trait-sets.")
    print()
    pick_set = set(picks)
    for traits in sorted(by_traits.keys()):
        rosters = by_traits[traits]
        header = f"  [{' + '.join(traits)}]"
        if len(rosters) > 1:
            header += f"  ({len(rosters)} rosters)"
        print(header)
        for roster in rosters:
            mates = [t for t in roster if t not in pick_set]
            print(f"     + {', '.join(mates)}")
        print()


def main():
    print("Computing all perfect 6-troop teams... ", end="", flush=True)
    all_teams = compute_perfect_teams()
    print(f"done ({len(all_teams)} teams).")
    print()
    print("Enter 1 or 2 troops, comma-separated (partial names OK, case-insensitive).")
    print("Examples:  bandit     |     pekka, monk     |     baby dragon, wizard")
    print("Type 'list' to see all troops, 'quit' to exit.")
    print()

    names = list(TROOPS.keys())
    # Allow one-shot CLI usage:
    #   python merge_tactics_lookup.py "Bandit"
    #   python merge_tactics_lookup.py "pekka, monk"
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        picks, err = resolve_query(query, names)
        if err:
            print(f"Error: {err}")
            sys.exit(1)
        show_results(picks, all_teams)
        return

    while True:
        try:
            query = input("troops> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not query:
            continue
        if query.lower() in ("quit", "exit", "q"):
            break
        if query.lower() == "list":
            print()
            for n in names:
                print(f"  {n}  ({TROOPS[n][0]} / {TROOPS[n][1]})")
            print()
            continue
        picks, err = resolve_query(query, names)
        if err:
            print(f"  -> {err}")
            continue
        show_results(picks, all_teams)


if __name__ == "__main__":
    main()
