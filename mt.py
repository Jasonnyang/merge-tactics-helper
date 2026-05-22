#!/usr/bin/env python3
"""
Merge Tactics CLI — find perfect-stack team compositions.

A "perfect" team is one where every active trait sits at exactly 2 stack:
  - 6 troops × 2 traits = 12 slots → 6 active traits at 2/2
  - 7 troops × 2 traits = 14 slots → 7 active traits at 2/2 (one troop is the
    bonus 7th with two random traits you supply)

Goblin is treated as a useless trait and excluded everywhere.

Run `python3 mt.py --help` for the subcommand list, or
`python3 mt.py <command> --help` for a single command's options.
"""
import argparse
import os
import sys
from itertools import combinations
from collections import Counter, defaultdict

# Default folder for auto-generated markdown reports
REPORTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports")


# --------------------------------------------------------------------------- #
# Data
# --------------------------------------------------------------------------- #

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

EXCLUDED_TRAITS = {"Goblin"}


# --------------------------------------------------------------------------- #
# Name resolution (case-/punctuation-insensitive, partial-match)
# --------------------------------------------------------------------------- #

def _norm(s):
    return "".join(ch for ch in s.lower() if ch.isalnum())


def _resolve(query, options):
    q = _norm(query)
    if not q:
        return None, "empty input"
    normed = {o: _norm(o) for o in options}
    for o, nn in normed.items():
        if nn == q:
            return o, None
    hits = [o for o, nn in normed.items() if q in nn]
    if len(hits) == 1:
        return hits[0], None
    if len(hits) > 1:
        return None, f"ambiguous — matches: {', '.join(hits)}"
    return None, f"no match for '{query}'"


def resolve_troop(q):
    return _resolve(q, TROOPS.keys())


def resolve_trait(q):
    return _resolve(q, ALL_TRAITS)


# --------------------------------------------------------------------------- #
# Core search
# --------------------------------------------------------------------------- #

def _candidate_troops(excluded):
    """Roster minus the user-excluded troops."""
    excluded = set(excluded)
    return [n for n in TROOPS if n not in excluded]


def perfect_six_teams(required=(), excluded=()):
    """Return list of (team, sorted-trait-tuple) for every perfect 6-troop team
    that includes every troop in `required` and none in `excluded`.
    Filters out Goblin-active teams."""
    required = set(required)
    pool = _candidate_troops(excluded)
    out = []
    for team in combinations(pool, 6):
        if not required.issubset(team):
            continue
        c = Counter()
        for t in team:
            c.update(TROOPS[t])
        if len(c) == 6 and all(v == 2 for v in c.values()):
            if EXCLUDED_TRAITS.isdisjoint(c.keys()):
                out.append((team, tuple(sorted(c.keys()))))
    return out


def perfect_six_teams_covering(trait_a, trait_b, required=(), excluded=()):
    """6-troop perfect teams whose 6 active traits include both trait_a and trait_b.
    Adding the 7th troop on top of these teams pushes A and B to 3-stack."""
    out = []
    for team, traits in perfect_six_teams(required=required, excluded=excluded):
        if trait_a in traits and trait_b in traits:
            out.append((team, traits))
    return out


def perfect_seven_teams(trait_a, trait_b, required=(), excluded=()):
    """Return list of (six-troop, sorted-7-trait-tuple) such that adding a 7th
    troop with traits (trait_a, trait_b) yields a perfect 7-trait team."""
    required = set(required)
    pool = _candidate_troops(excluded)
    out = []
    for six in combinations(pool, 6):
        if not required.issubset(six):
            continue
        c = Counter()
        for t in six:
            c.update(TROOPS[t])
        c[trait_a] += 1
        c[trait_b] += 1
        if len(c) == 7 and all(v == 2 for v in c.values()):
            if EXCLUDED_TRAITS.isdisjoint(c.keys()):
                out.append((six, tuple(sorted(c.keys()))))
    return out


# --------------------------------------------------------------------------- #
# Output formatting
# --------------------------------------------------------------------------- #

def _print_grouped(teams, picks=(), label_prefix="  ", md=None):
    """Group teams by trait-set; print to stdout; if `md` (a list) is provided,
    also append a markdown version to it."""
    pick_set = set(picks)
    by_traits = defaultdict(list)
    for team, traits in teams:
        by_traits[traits].append(team)
    for traits in sorted(by_traits.keys()):
        rosters = by_traits[traits]
        header = f"{label_prefix}[{' + '.join(traits)}]"
        if len(rosters) > 1:
            header += f"  ({len(rosters)} rosters)"
        print(header)
        if md is not None:
            md_h = f"### {' + '.join(traits)}"
            if len(rosters) > 1:
                md_h += f" ({len(rosters)} rosters)"
            md.append(md_h)
            md.append("")
        for roster in rosters:
            mates = [t for t in roster if t not in pick_set]
            print(f"{label_prefix}   + {', '.join(mates)}")
            if md is not None:
                md.append(f"- {', '.join(mates)}")
        print()
        if md is not None:
            md.append("")


def _save_md(path, lines):
    """Write a list of markdown lines to `path` and report it on stderr."""
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w") as f:
        f.write("\n".join(lines).rstrip() + "\n")
    print(f"(saved markdown report to {path})", file=sys.stderr)


def _auto_md_path(command):
    """Generate reports/<command>.md path — same file each run, overwritten."""
    return os.path.join(REPORTS_DIR, f"{command}.md")


def _resolve_md_path(args, command, *_parts):
    """Return the md output path to use, or None if disabled.
    Priority: explicit --md > --no-md disables > stable per-command auto path."""
    if getattr(args, "no_md", False):
        return None
    if getattr(args, "md", None):
        return args.md
    return _auto_md_path(command)


def existing_troop_with_traits(a, b):
    pair = frozenset((a, b))
    for name, traits in TROOPS.items():
        if frozenset(traits) == pair:
            return name
    return None


# --------------------------------------------------------------------------- #
# Subcommands
# --------------------------------------------------------------------------- #

def cmd_troops(args):
    if args.name:
        name, err = resolve_troop(args.name)
        if err:
            print(f"error: {err}", file=sys.stderr)
            sys.exit(1)
        a, b = TROOPS[name]
        marks = []
        if a in EXCLUDED_TRAITS or b in EXCLUDED_TRAITS:
            marks.append("(carries excluded trait)")
        print(f"{name}: {a} / {b}  {' '.join(marks)}".rstrip())
        return
    print(f"{len(TROOPS)} troops:")
    for n, (a, b) in TROOPS.items():
        excl = "  *" if a in EXCLUDED_TRAITS or b in EXCLUDED_TRAITS else ""
        print(f"  {n:<20s} {a} / {b}{excl}")
    if EXCLUDED_TRAITS:
        print()
        print(f"  *  troop carries an excluded trait ({', '.join(EXCLUDED_TRAITS)})")


def cmd_traits(args):
    print(f"{len(ALL_TRAITS)} traits ({len(EXCLUDED_TRAITS)} excluded):")
    for t in ALL_TRAITS:
        marker = "  (excluded)" if t in EXCLUDED_TRAITS else ""
        print(f"  {t}{marker}")


def _resolve_troop_list(raws, label):
    """Resolve a list of troop names, error on dup or empty."""
    out = []
    for raw in (raws or []):
        name, err = resolve_troop(raw)
        if err:
            print(f"error: {label} '{raw}': {err}", file=sys.stderr)
            sys.exit(1)
        out.append(name)
    if len(set(out)) != len(out):
        print(f"error: duplicate troops in {label}", file=sys.stderr)
        sys.exit(1)
    return out


def cmd_lookup(args):
    picks = _resolve_troop_list(args.troops, "input")
    excluded = _resolve_troop_list(args.without, "--without")

    overlap = set(picks) & set(excluded)
    if overlap:
        print(f"error: troop(s) both included and excluded: {', '.join(sorted(overlap))}",
              file=sys.stderr)
        sys.exit(1)

    teams = perfect_six_teams(required=picks, excluded=excluded)
    pick_label = ", ".join(picks)
    print()
    head = f"Lookup: {pick_label or '(no filter)'}"
    if excluded:
        head += f"   |   excluding: {', '.join(excluded)}"
    print(head)

    md = []
    md.append(f"# Merge Tactics — Lookup")
    md.append("")
    md.append(f"**Required troops:** {pick_label or '(none)'}  ")
    if excluded:
        md.append(f"**Excluded troops:** {', '.join(excluded)}  ")
    md.append("")

    if not teams:
        if picks or excluded:
            unfiltered = perfect_six_teams()
            if picks:
                also_without_exclude = perfect_six_teams(required=picks)
                print(f"  0 perfect teams match these filters.")
                md.append("**0 perfect teams match these filters.**")
                if also_without_exclude:
                    msg = (f"With required but no exclude: {len(also_without_exclude)} teams; "
                           f"unconstrained: {len(unfiltered)}.")
                    print(f"  ({msg})")
                    md.append(f"({msg})")
                else:
                    msg = f"Unconstrained pool has {len(unfiltered)} teams total."
                    print(f"  ({msg})")
                    md.append(f"({msg})")
            else:
                msg = f"Unconstrained pool has {len(unfiltered)} teams total."
                print(f"  0 perfect teams in the remaining pool.")
                print(f"  ({msg})")
                md.append("**0 perfect teams in the remaining pool.**")
                md.append(f"({msg})")
        else:
            print("  0 perfect teams.")
            md.append("**0 perfect teams.**")
        md_path = _resolve_md_path(args, "lookup", *picks)
        if md_path:
            _save_md(md_path, md)
        return

    by_traits = defaultdict(list)
    for team, traits in teams:
        by_traits[traits].append(team)
    summary = f"{len(teams)} perfect teams across {len(by_traits)} trait-sets."
    print(f"  {summary}")
    print()
    md.append(f"**{summary}**")
    md.append("")
    _print_grouped(teams, picks=picks, md=md)
    md_path = _resolve_md_path(args, "lookup", *picks, *(excluded and ["without"] + list(excluded) or []))
    if md_path:
        _save_md(md_path, md)


def cmd_seventh(args):
    a, err = resolve_trait(args.trait_a)
    if err:
        print(f"error: trait 1: {err}", file=sys.stderr); sys.exit(1)
    b, err = resolve_trait(args.trait_b)
    if err:
        print(f"error: trait 2: {err}", file=sys.stderr); sys.exit(1)
    if a == b:
        print("error: the two traits must be different", file=sys.stderr); sys.exit(1)
    if a in EXCLUDED_TRAITS or b in EXCLUDED_TRAITS:
        bad = a if a in EXCLUDED_TRAITS else b
        print(f"error: {bad} is excluded — any team using it would activate {bad}",
              file=sys.stderr)
        sys.exit(1)

    required = _resolve_troop_list(args.with_, "--with")
    if len(required) > 2:
        print("error: at most 2 troops in --with", file=sys.stderr); sys.exit(1)
    for name in required:
        bad = set(TROOPS[name]) & EXCLUDED_TRAITS
        if bad:
            print(f"error: {name} carries excluded trait(s) {', '.join(bad)} — would never appear",
                  file=sys.stderr)
            sys.exit(1)

    excluded = _resolve_troop_list(args.without, "--without")
    overlap = set(required) & set(excluded)
    if overlap:
        print(f"error: troop(s) both required and excluded: {', '.join(sorted(overlap))}",
              file=sys.stderr)
        sys.exit(1)

    teams = perfect_seven_teams(a, b, required=required, excluded=excluded)
    label = f"7th troop traits: {a} + {b}"
    if required:
        label += f"   |   must include: {', '.join(required)}"
    if excluded:
        label += f"   |   excluding: {', '.join(excluded)}"
    print()
    print(label)

    md = []
    md.append(f"# Merge Tactics — 7th Troop: {a} + {b}")
    md.append("")
    if required:
        md.append(f"**Must include:** {', '.join(required)}  ")
    if excluded:
        md.append(f"**Excluded:** {', '.join(excluded)}  ")
    md.append("")

    if not teams:
        unfiltered = perfect_seven_teams(a, b)
        if required or excluded:
            if unfiltered:
                only_required = perfect_seven_teams(a, b, required=required) if required else unfiltered
                print(f"  0 teams match these filters.")
                md.append("**0 teams match these filters.**")
                if excluded and only_required:
                    msg = (f"With --with but no --without: {len(only_required)} teams; "
                           f"trait-pair total: {len(unfiltered)}.")
                else:
                    msg = f"Trait-pair has {len(unfiltered)} teams unconstrained."
                print(f"  ({msg})")
                md.append(f"({msg})")
                md_path = _resolve_md_path(args, "seventh", a, b)
                if md_path:
                    _save_md(md_path, md)
                return
            print("  0 perfect 7-trait teams for this trait pair.")
            md.append("**0 perfect 7-trait teams for this trait pair.**")
        else:
            dup = existing_troop_with_traits(a, b)
            print("  0 perfect 7-trait teams for this trait pair.")
            md.append("**0 perfect 7-trait teams for this trait pair.**")
            if dup:
                note = (f"{a}+{b} matches existing troop {dup}. "
                        f"Empirically every pair matching an existing troop has no 7-trait solution.")
                print(f"  (Note: {a}+{b} matches existing troop {dup}.")
                print(f"   Every pair matching an existing troop has no 7-trait solution.)")
            else:
                note = f"No 7-cycle in the trait graph connects {a} and {b} through 5 other distinct traits."
                print(f"  (No 7-cycle in the trait graph connects {a} and {b} through")
                print(f"   5 other distinct traits.)")
            md.append(f"_{note}_")

        # Fallback: 6-troop perfect teams whose 6 active traits include both
        # of the 7th's traits. Adding the 7th pushes A and B to 3-stack.
        fallback = perfect_six_teams_covering(a, b, required=required, excluded=excluded)
        print()
        md.append("")
        if not fallback:
            relaxed = perfect_six_teams(required=required, excluded=excluded)
            if relaxed:
                covers_a = [tm for tm in relaxed if a in tm[1]]
                covers_b = [tm for tm in relaxed if b in tm[1]]
                print(f"  Fallback also empty: no 6-troop perfect team has BOTH {a} and {b}.")
                print(f"  (6-teams covering only {a}: {len(covers_a)}; only {b}: {len(covers_b)};")
                print(f"   total 6-trait perfect teams matching filters: {len(relaxed)})")
                md.append(f"## Fallback also empty")
                md.append("")
                md.append(f"No 6-troop perfect team activates both **{a}** and **{b}**.")
                md.append("")
                md.append(f"- 6-teams covering only {a}: {len(covers_a)}")
                md.append(f"- 6-teams covering only {b}: {len(covers_b)}")
                md.append(f"- total 6-trait perfect teams matching filters: {len(relaxed)}")
            else:
                print("  No 6-troop perfect teams match these filters either.")
                md.append("**No 6-troop perfect teams match these filters either.**")
            md_path = _resolve_md_path(args, "seventh", a, b)
            if md_path:
                _save_md(md_path, md)
            return

        head = (f"FALLBACK — {len(fallback)} 6-troop perfect teams whose 6 active traits "
                f"include both {a} and {b}. Adding the 7th troop pushes those two traits "
                f"from 2-stack to 3-stack.")
        print(f"  FALLBACK — {len(fallback)} 6-troop perfect teams whose 6 active traits")
        print(f"  include both {a} and {b}. Adding the 7th troop pushes those two traits")
        print(f"  from 2-stack to 3-stack.")
        print()
        md.append("## Fallback: 6-trait perfect teams covering both")
        md.append("")
        md.append(f"{len(fallback)} 6-troop perfect teams whose 6 active traits include both "
                  f"**{a}** and **{b}**. Adding the 7th troop pushes those two traits from "
                  f"2-stack to 3-stack.")
        md.append("")
        _print_grouped(fallback, picks=required, md=md)
        md_path = _resolve_md_path(args, "seventh", a, b)
        if md_path:
            _save_md(md_path, md)
        return

    by_traits = defaultdict(list)
    for six, traits in teams:
        by_traits[traits].append(six)
    summary = f"{len(teams)} rosters across {len(by_traits)} trait-sets."
    print(f"  {summary}")
    print()
    md.append(f"**{summary}**")
    md.append("")
    _print_grouped(teams, picks=required, md=md)
    md_path = _resolve_md_path(args, "seventh", a, b)
    if md_path:
        _save_md(md_path, md)


def cmd_all(args):
    teams = perfect_six_teams()
    print(f"All {len(teams)} perfect 6-troop teams:")
    print()
    md = [f"# Merge Tactics — All Perfect 6-Troop Teams", "",
          f"**{len(teams)} teams total.**", ""]
    _print_grouped(teams, md=md)
    md_path = _resolve_md_path(args, "all")
    if md_path:
        _save_md(md_path, md)


def cmd_sweep(args):
    sixes = []
    for six in combinations(TROOPS.keys(), 6):
        c = Counter()
        for t in six:
            c.update(TROOPS[t])
        if EXCLUDED_TRAITS.isdisjoint(c.keys()) or True:
            # keep all sixes; filter Goblin at the trait-pair test below
            sixes.append((six, c))

    print(f"Sweeping {len(ALL_TRAITS)*(len(ALL_TRAITS)-1)//2} unordered trait pairs...")
    results = {}
    for a, b in combinations(ALL_TRAITS, 2):
        if a in EXCLUDED_TRAITS or b in EXCLUDED_TRAITS:
            continue
        n = 0
        for six, c in sixes:
            if c.get(a, 0) != 1 or c.get(b, 0) != 1:
                continue
            if len(c) != 7:
                continue
            if not all(v == 2 for k, v in c.items() if k not in (a, b)):
                continue
            if not EXCLUDED_TRAITS.isdisjoint(c.keys()):
                continue
            n += 1
        results[(a, b)] = n

    with_solutions = [(p, n) for p, n in results.items() if n > 0]
    without = [p for p, n in results.items() if n == 0]
    print()
    print(f"{len(with_solutions)} pairs with ≥1 valid team, {len(without)} pairs with none.")
    print()
    print("Pairs WITH solutions (highest first):")
    for (a, b), n in sorted(with_solutions, key=lambda x: -x[1]):
        print(f"  {a:10s} + {b:10s}  ->  {n}")
    if without:
        print()
        print("Pairs with NO valid team:")
        for a, b in without:
            print(f"  {a} + {b}")


def cmd_report(args):
    teams = perfect_six_teams()
    troop_freq = Counter()
    trait_freq_in_sets = Counter()
    by_traits = defaultdict(list)
    for team, traits in teams:
        by_traits[traits].append(team)
        for t in team:
            troop_freq[t] += 1
    for ts in by_traits:
        for tr in ts:
            trait_freq_in_sets[tr] += 1

    lines = []
    W = lines.append
    W("# Merge Tactics — Perfect 6-Troop Teams")
    W("")
    W(f"**Total valid teams:** {len(teams)}  ")
    W(f"**Distinct trait-set combinations:** {len(by_traits)}  ")
    W(f"**Excluded traits:** {', '.join(EXCLUDED_TRAITS) or '(none)'}")
    W("")
    W("## Troop appearance frequency")
    W("")
    W("| Troop | Teams |")
    W("|---|---|")
    for t, c in troop_freq.most_common():
        W(f"| {t} | {c} |")
    for t in TROOPS:
        if t not in troop_freq:
            W(f"| {t} | 0 |")
    W("")
    W("## Trait appearance frequency (across distinct trait-sets)")
    W("")
    W("| Trait | Sets it appears in |")
    W("|---|---|")
    for tr, c in trait_freq_in_sets.most_common():
        W(f"| {tr} | {c} |")
    W("")
    W("## Trait-sets with multiple team options")
    W("")
    multi = sorted(((ts, ts_teams) for ts, ts_teams in by_traits.items() if len(ts_teams) > 1),
                   key=lambda x: (-len(x[1]), x[0]))
    for ts, ts_teams in multi:
        W(f"### {' + '.join(ts)}  ({len(ts_teams)} teams)")
        for team in ts_teams:
            W(f"- {', '.join(team)}")
        W("")
    W("## Full enumeration")
    W("")
    for ts in sorted(by_traits.keys()):
        ts_teams = by_traits[ts]
        W(f"**{' + '.join(ts)}**" + (f" — {len(ts_teams)} teams" if len(ts_teams) > 1 else ""))
        for team in ts_teams:
            W(f"- {', '.join(team)}")
        W("")

    out_path = args.output
    with open(out_path, "w") as f:
        f.write("\n".join(lines))
    print(f"wrote {out_path} ({len(lines)} lines, {len(teams)} teams)")


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #

def build_parser():
    p = argparse.ArgumentParser(
        prog="mt",
        description="Merge Tactics team-finder. Run a subcommand or 'mt <cmd> --help'.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Examples:
  mt troops                              list all troops
  mt troops bandit                       show one troop's traits
  mt traits                              list all traits

  mt lookup bandit                       perfect teams containing Bandit
  mt lookup pekka monk                   perfect teams containing both
  mt lookup bandit --without witch       ...but not using Witch

  mt seventh marksman superstar          7th-troop teams for that trait pair
  mt seventh ace clan --with bandit      ...also requiring Bandit
  mt seventh ace clan --with bandit monk ...requiring both
  mt seventh ace clan --without giant    ...excluding Giant

  mt all                                 dump every perfect 6-troop team
  mt sweep                               sweep all 7th-troop trait pairs
  mt report                              write perfect_teams.md

  lookup / seventh / all auto-save markdown to ./reports/<command>.md
  (same file each run, overwritten). Use --md PATH for a custom path, or
  --no-md to skip writing:
  mt lookup bandit                         # writes reports/lookup.md
  mt seventh marksman superstar --md ms.md # custom path
  mt all --no-md                           # console only, no file
""",
    )
    sub = p.add_subparsers(dest="cmd", metavar="<command>")
    sub.required = True

    sp = sub.add_parser("troops", help="list all troops, or show one's traits")
    sp.add_argument("name", nargs="?", help="troop name (partial OK)")
    sp.set_defaults(func=cmd_troops)

    sp = sub.add_parser("traits", help="list all traits")
    sp.set_defaults(func=cmd_traits)

    sp = sub.add_parser("lookup", help="find perfect 6-troop teams containing 1-2 troops")
    sp.add_argument("troops", nargs="+", help="1 or 2 troop names (partial OK)")
    sp.add_argument("--without", nargs="+", metavar="TROOP",
                    help="exclude these troops from any team")
    sp.add_argument("--md", metavar="PATH", help="write markdown to PATH (default: ./reports/<command>.md, overwritten each run)")
    sp.add_argument("--no-md", action="store_true", help="disable the default markdown output")
    sp.set_defaults(func=cmd_lookup)

    sp = sub.add_parser("seventh", help="find 6-troop bases for a 7th troop with given random traits")
    sp.add_argument("trait_a", help="first trait of the 7th troop")
    sp.add_argument("trait_b", help="second trait of the 7th troop")
    sp.add_argument("--with", dest="with_", nargs="+", metavar="TROOP",
                    help="require these 1-2 troops in the 6-troop base")
    sp.add_argument("--without", nargs="+", metavar="TROOP",
                    help="exclude these troops from any team")
    sp.add_argument("--md", metavar="PATH", help="write markdown to PATH (default: ./reports/<command>.md, overwritten each run)")
    sp.add_argument("--no-md", action="store_true", help="disable the default markdown output")
    sp.set_defaults(func=cmd_seventh)

    sp = sub.add_parser("all", help="dump every perfect 6-troop team")
    sp.add_argument("--md", metavar="PATH", help="write markdown to PATH (default: ./reports/<command>.md, overwritten each run)")
    sp.add_argument("--no-md", action="store_true", help="disable the default markdown output")
    sp.set_defaults(func=cmd_all)

    sp = sub.add_parser("sweep", help="sweep all 7th-troop trait pairs and show solution counts")
    sp.set_defaults(func=cmd_sweep)

    sp = sub.add_parser("report", help="generate the perfect_teams.md report")
    sp.add_argument("-o", "--output", default="perfect_teams.md", help="output path (default: perfect_teams.md)")
    sp.set_defaults(func=cmd_report)

    return p


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
