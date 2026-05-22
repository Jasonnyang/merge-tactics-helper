#!/usr/bin/env python3
"""
Seven-troop mode: a 7th troop has two random traits (you enter them).
Find every 6-troop combination from the roster such that the resulting 7-troop
team activates 7 distinct traits, each at exactly 2 stack.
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

ALL_TRAITS = sorted({tr for pair in TROOPS.values() for tr in pair})

EXCLUDED_TRAITS = {"Goblin"}  # Goblin trait is considered useless; skip teams that activate it


def _norm(s):
    return "".join(ch for ch in s.lower() if ch.isalnum())


def resolve_trait(query):
    q = _norm(query)
    if not q:
        return None, "empty input"
    normed = {t: _norm(t) for t in ALL_TRAITS}
    for t, nn in normed.items():
        if nn == q:
            return t, None
    hits = [t for t, nn in normed.items() if q in nn]
    if len(hits) == 1:
        return hits[0], None
    if len(hits) > 1:
        return None, f"ambiguous — matches: {', '.join(hits)}"
    return None, f"no trait matches '{query}'"


def resolve_troop(query):
    q = _norm(query)
    if not q:
        return None, "empty input"
    normed = {n: _norm(n) for n in TROOPS}
    for n, nn in normed.items():
        if nn == q:
            return n, None
    hits = [n for n, nn in normed.items() if q in nn]
    if len(hits) == 1:
        return hits[0], None
    if len(hits) > 1:
        return None, f"ambiguous — matches: {', '.join(hits)}"
    return None, f"no troop matches '{query}'"


def find_teams(trait_a, trait_b, required=()):
    """Return list of (six-troop tuple, full-7-trait-set tuple).
    `required` is an iterable of troop names that must all appear in the 6-troop base."""
    required_set = set(required)
    results = []
    # The 7th troop contributes one of each. Among the 6 chosen troops the
    # multiset of traits must be: trait_a x1, trait_b x1, plus 5 OTHER traits x2 each.
    for six in combinations(TROOPS.keys(), 6):
        if not required_set.issubset(six):
            continue
        c = Counter()
        for t in six:
            c.update(TROOPS[t])
        c[trait_a] += 1
        c[trait_b] += 1
        if len(c) == 7 and all(v == 2 for v in c.values()):
            if EXCLUDED_TRAITS.isdisjoint(c.keys()):
                results.append((six, tuple(sorted(c.keys()))))
    return results


def existing_troop_with_traits(a, b):
    pair = frozenset((a, b))
    for name, traits in TROOPS.items():
        if frozenset(traits) == pair:
            return name
    return None


def show(trait_a, trait_b, required, results):
    print()
    label = f"7th troop traits: {trait_a} + {trait_b}"
    if required:
        label += f"   |   must include: {', '.join(required)}"
    print(label)
    if not results:
        if required:
            # Did the unfiltered search find anything? Helps the user diagnose.
            unfiltered = find_teams(trait_a, trait_b)
            if unfiltered:
                print(f"No team includes all of: {', '.join(required)}.")
                print(f"(Without that constraint, there are {len(unfiltered)} valid teams.)")
            else:
                print("No 6-troop combination produces a perfect 7-trait team with this 7th troop.")
        else:
            dup = existing_troop_with_traits(trait_a, trait_b)
            print("No 6-troop combination produces a perfect 7-trait team with this 7th troop.")
            if dup:
                print(f"(Note: {trait_a}+{trait_b} are also {dup}'s traits. Empirically every pair")
                print(f" that matches an existing troop has no 7-trait solution.)")
            else:
                print(f"(The trait graph has no 7-cycle connecting {trait_a} and {trait_b} through")
                print(f" 5 other distinct traits.)")
        print()
        return

    by_traits = defaultdict(list)
    for six, traits in results:
        by_traits[traits].append(six)

    print(f"Found {len(results)} valid 6-troop rosters across {len(by_traits)} distinct trait-sets.")
    print()
    required_set = set(required)
    for traits in sorted(by_traits.keys()):
        rosters = by_traits[traits]
        header = f"  [{' + '.join(traits)}]"
        if len(rosters) > 1:
            header += f"  ({len(rosters)} rosters)"
        print(header)
        for roster in rosters:
            if required_set:
                others = [t for t in roster if t not in required_set]
                print(f"     + {', '.join(others)}")
            else:
                print(f"     + {', '.join(roster)}")
        print()


def parse_input(raw):
    """Parse 'traitA, traitB' or 'traitA, traitB | troop1[, troop2]'.
    Returns ((trait_a, trait_b, [required_troops]), error)."""
    troops_part = ""
    if "|" in raw:
        traits_part, troops_part = raw.split("|", 1)
    else:
        traits_part = raw

    parts = [p for p in (s.strip() for s in traits_part.split(",")) if p]
    if len(parts) != 2:
        return None, "enter exactly 2 traits, comma-separated (e.g. 'Dragon, Fire')"
    a, err = resolve_trait(parts[0])
    if err:
        return None, f"trait 1: {err}"
    b, err = resolve_trait(parts[1])
    if err:
        return None, f"trait 2: {err}"
    if a == b:
        return None, "the two traits must be different (a troop has 2 different traits)"
    if a in EXCLUDED_TRAITS or b in EXCLUDED_TRAITS:
        bad = a if a in EXCLUDED_TRAITS else b
        return None, f"{bad} is excluded — any team using it would activate {bad}"

    required = []
    if troops_part.strip():
        troop_names = [p for p in (s.strip() for s in troops_part.split(",")) if p]
        if len(troop_names) > 2:
            return None, "specify at most 2 required troops after the '|'"
        for tn in troop_names:
            name, terr = resolve_troop(tn)
            if terr:
                return None, f"troop '{tn}': {terr}"
            required.append(name)
        if len(required) == 2 and required[0] == required[1]:
            return None, "the two required troops must be different"
        # Reject required troops that bring in an excluded trait
        for n in required:
            bad = set(TROOPS[n]) & EXCLUDED_TRAITS
            if bad:
                return None, f"{n} carries excluded trait(s) {', '.join(bad)} — would never appear in a valid team"

    return (a, b, required), None


def main():
    print("7th-troop mode: enter the two random traits of the bonus troop.")
    print("Optional: add '|' then 1 or 2 required troops to filter the 6-troop base.")
    print("Examples:")
    print("    marksman, superstar")
    print("    marksman, superstar | bandit")
    print("    ace, clan | monk, valkyrie")
    print(f"Available traits: {', '.join(ALL_TRAITS)}")
    print("Type 'traits' to re-list traits, 'troops' to list troops, 'quit' to exit.")
    print()

    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        picks, err = parse_input(query)
        if err:
            print(f"Error: {err}")
            sys.exit(1)
        a, b, required = picks
        show(a, b, required, find_teams(a, b, required))
        return

    while True:
        try:
            query = input("traits[|troops]> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not query:
            continue
        if query.lower() in ("quit", "exit", "q"):
            break
        if query.lower() in ("traits", "list"):
            print(f"  {', '.join(ALL_TRAITS)}")
            continue
        if query.lower() == "troops":
            for n in TROOPS:
                print(f"  {n}  ({TROOPS[n][0]} / {TROOPS[n][1]})")
            continue
        picks, err = parse_input(query)
        if err:
            print(f"  -> {err}")
            continue
        a, b, required = picks
        show(a, b, required, find_teams(a, b, required))


if __name__ == "__main__":
    main()
