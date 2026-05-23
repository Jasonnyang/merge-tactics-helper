# Merge Tactics Team Finder

A small tool for exploring "perfect-stack" team compositions in Clash Royale's
Merge Tactics minigame (Season 8, May 2026). Comes in two flavors:

- **Web UI** — point-and-click site at
  [jasonnyang.github.io/merge-tactics-helper](https://jasonnyang.github.io/merge-tactics-helper/)
  (all logic runs client-side, no server)
- **Python CLI** — `mt.py` for terminal use, scripting, and bulk markdown reports

A **perfect team** is one where every active trait sits at exactly 2-stack:

- **6 troops** × 2 traits = 12 slots → **6 active traits at 2/2**
- **7 troops** × 2 traits = 14 slots → **7 active traits at 2/2** (the 7th is
  the bonus troop in 7-troop modes; it has two random traits that you supply)

The Goblin trait is treated as useless and filtered out of every result.

---

## Quick start

```bash
cd /Users/jason/Code/Projects/merge
python3 mt.py --help
```

That's it — single entry point, single file, no dependencies beyond Python 3.

---

## Subcommands

| Command | What it does |
|---|---|
| `mt.py troops [NAME]` | List all troops, or show one troop's traits |
| `mt.py traits` | List all traits in the pool |
| `mt.py lookup TROOP [TROOP2] [--without ...]` | Find perfect 6-troop teams containing 1 or 2 troops |
| `mt.py seventh TRAIT_A TRAIT_B [--with ...] [--without ...]` | Find 6-troop bases for a 7th troop with the given random traits |
| `mt.py all` | Dump every perfect 6-troop team |
| `mt.py sweep` | Sweep all 7th-troop trait pairs and report solution counts |
| `mt.py report [-o FILE]` | Write a Markdown report of every perfect 6-troop team |

Run `python3 mt.py <command> --help` for the per-command flags.

---

## Examples

### Roster lookup

```bash
python3 mt.py troops                  # list all 26 troops
python3 mt.py troops pekka            # show one troop's traits
python3 mt.py traits                  # list all 14 traits
```

### Finding 6-troop perfect teams

```bash
# Every perfect team that includes Bandit
python3 mt.py lookup bandit

# Teams that include BOTH Bandit and Monk
python3 mt.py lookup pekka monk

# Teams with Bandit but never Witch or Executioner
python3 mt.py lookup bandit --without witch executioner

# Avoid the Dragon shell entirely
python3 mt.py lookup bandit --without "baby dragon" wizard "skeleton dragons"
```

### Finding 7-troop perfect teams (with a bonus 7th troop)

The 7th troop has **two random traits** that you enter. The CLI then finds
every 6-troop base that, combined with that 7th, produces a perfect 7-trait
team (each trait at exactly 2 stack).

```bash
# Bare — every 6-troop base that works with a 7th rolling Marksman+Superstar
python3 mt.py seventh marksman superstar

# Require specific troops in the base
python3 mt.py seventh ace clan --with bandit
python3 mt.py seventh ace clan --with bandit monk

# Exclude troops you don't have or don't want
python3 mt.py seventh marksman superstar --without giant

# Combine the two
python3 mt.py seventh marksman superstar --with bandit --without giant
```

### Bulk views

```bash
# Dump every perfect 6-troop team to stdout
python3 mt.py all

# Sweep all 91 trait pairs and show which have valid 7-troop teams
python3 mt.py sweep

# Generate a markdown report with frequency tables and the full enumeration
python3 mt.py report                  # writes perfect_teams.md
python3 mt.py report -o my_report.md  # custom path
```

### Saving any result as markdown

`lookup`, `seventh`, and `all` **auto-save** a markdown copy of their output
to a stable per-command file, **overwritten on every run** (no timestamped
history):

| Command | File |
|---|---|
| `mt.py lookup ...` | `reports/lookup.md` |
| `mt.py seventh ...` | `reports/seventh.md` |
| `mt.py all` | `reports/all.md` |

The fallback path in `seventh` is included in the saved file.

Override or disable:

```bash
python3 mt.py lookup bandit --md custom.md   # write to custom.md instead
python3 mt.py lookup bandit --no-md          # console only, no file written
```

For a full-fat report with frequency tables across the whole roster, use
`mt.py report` instead — that command writes the same comprehensive doc as
before.

---

## How input matching works

Troop and trait names accept:

- **Case-insensitive matches** — `bandit`, `Bandit`, `BANDIT` all work
- **Punctuation-insensitive matches** — `pekka` resolves to `P.E.K.K.A`
- **Partial substring matches** — `exec` → `Executioner`, `baby` → `Baby Dragon`
- **Ambiguous prefixes show all candidates** — `goblin` lists Goblins, Goblin
  Demolisher, Goblin Machine, Dart Goblin and asks you to be more specific

For multi-word names on the command line, use quotes: `"baby dragon"`,
`"skeleton dragons"`, `"goblin demolisher"`.

---

## What the math guarantees

For a perfect team, every present trait must hit exactly 2-stack — the trait
slots and active-trait counts have to multiply out exactly:

- 6 troops × 2 traits = 12 slots → must fit into 6 traits × 2 stack
- 7 troops × 2 traits = 14 slots → must fit into 7 traits × 2 stack

So **no inactive traits and no over-stacked traits** in any result. If a search
returns 0 teams for a 7th-troop pair, the CLI explains why:

- If the pair matches an existing troop's exact traits (e.g. Tank+Noble = Knight),
  no 7-trait perfect team exists for that pair. Empirically true for all 26
  existing-troop pairs.
- Otherwise, the trait graph just lacks a 7-cycle through that pair.

---

## Useful pattern: figuring out which 7th-troop rolls are worth playing for

```bash
python3 mt.py sweep
```

Top rolls (most flexible bonus traits for the 7th troop, after the Goblin
filter):

| Trait pair | Valid 6-troop bases |
|---|---|
| Marksman + Superstar | 56 |
| Hinder + Superstar | 53 |
| Marksman + Warrior | 52 |
| Assassin + Superstar | 51 |
| Clan + Titan | 50 |

49 of 91 trait pairs have **no** valid 7-trait teams. If your 7th rolls one of
those, settle for a 6-trait perfect comp instead.

---

## Files in this folder

| File | Purpose |
|---|---|
| `mt.py` | The unified CLI — the main entry point. Self-contained. |
| `README.md` | This file. |
| `merge_tactics_troops.md` | Reference doc of all 26 troops and their traits. |
| `merge_tactics_perfect_teams.md` | A previously generated full report. Regenerate with `mt.py report`. |
| `merge_tactics_perfect_teams.txt` | Older plain-text dump. |
| `merge_tactics_lookup.py` | Legacy script, superseded by `mt.py lookup`. |
| `merge_tactics_seventh.py` | Legacy script, superseded by `mt.py seventh`. |
| `merge_tactics_solver.py` | Legacy script, superseded by `mt.py all`. |
| `merge_tactics_report.py` | Legacy script, superseded by `mt.py report`. |
| `sweep_pairs.py` | Legacy script, superseded by `mt.py sweep`. |

All the legacy scripts still run, but `mt.py` is the recommended interface.

---

## Editing the troop or trait lists

If a new season changes the roster:

1. Open `mt.py` and edit the `TROOPS` dict at the top.
2. To exclude another trait globally (in addition to Goblin), add it to
   `EXCLUDED_TRAITS` on the same page.
3. No other changes are needed — every subcommand reads from those constants.

Then regenerate the cached report: `python3 mt.py report`.
