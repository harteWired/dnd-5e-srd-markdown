# D&D 5e (2024) SRD 5.2.1 — Atomized Markdown

A fork of [downfallx/dnd-5e-srd-markdown](https://github.com/downfallx/dnd-5e-srd-markdown) that splits the consolidated topic files into a one-file-per-entry layout. Every spell, monster, magic item, class, species, and background lives in its own markdown file — designed for direct linking from Obsidian vaults, retrieval-augmented LLMs, and any tool that wants surgical reads of individual rules content.

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![D&D 5e 2024](https://img.shields.io/badge/D%26D%205e-2024%20(5.2.1)-red.svg)](https://www.dndbeyond.com/)

## Why atomize?

The upstream repo ships SRD 5.2.1 as 13 large topic files: `spells.md` (319 KB), `classes.md` (292 KB), `monsters-A-Z.md`, etc. That's great for whole-file scans but wasteful when you only need one entry. Splitting at entry granularity:

- **LLM tool calls and RAG**: read one ~2 KB file for "what does Fireball do?" instead of loading 319 KB.
- **Obsidian wiki-linking**: `[[Fireball]]` resolves; backlinks work; per-entry metadata sticks.
- **Diffs and history**: per-entry git history, not a giant per-file blame.
- **Grep is unchanged**: `grep -l necrotic Spells/*.md` is the same complexity.

For aggregate queries (long-context analysis, hand-feeding the whole catalog to a tool), `source/` keeps the upstream consolidated files unchanged.

## Layout

```
Spells/                   339 files — one per spell
Monsters/                 330 files — one per stat block (creatures + animals)
Magic Items/              261 files — one per item, plus intro
Classes/                   12 files — one per class
Species/                   10 files — 9 species + intro
Backgrounds/                5 files — 4 backgrounds + intro
Equipment/                 14 topic files — Weapons, Armor, Tools, …
Gameplay/                   9 topic files — Combat, D20 Tests, Exploration, …
Gamemastering/              9 topic files — DM-side rules toolbox
Feats.md                    All 17 SRD feats in one file (small + cohesive)
Character Creation.md       Creation overview (small + cohesive)
Rules Glossary.md           Conditions, terminology (intentionally not split)
source/                     Upstream consolidated topic files, unchanged
_split_srd.py               Deterministic splitter (re-runnable)
SOURCE.md                   Provenance + splitter behavior notes
```

## Reproducing or updating from upstream

If `downfallx` ships an upstream update:

```bash
git remote add upstream https://github.com/downfallx/dnd-5e-srd-markdown.git
git fetch upstream
# pull just the topic markdown files into source/
git checkout upstream/master -- '*.md'
mv animals.md character-creation.md character-origins.md classes.md \
   equipment.md feats.md gameplay-toolbox.md magic-items.md \
   monsters-A-Z.md monsters.md playing-the-game.md rules-glossary.md \
   spells.md source/

python3 _split_srd.py     # regenerate atomized layout
git add . && git commit -m "Sync upstream + re-split"
```

The splitter is deterministic — same input always produces the same atomized output.

## Notable splitter behaviors

A few non-obvious decisions, documented in `SOURCE.md`:

- **Spells**: walks H4 entries after `## Spell Descriptions` using a signature-line heuristic (`_Level N <School> (...)_`) to skip sub-stat-block H4s like `Animated Object` and rogue H2 stat blocks like `Otherworldly Steed` that upstream leaves at inconsistent header levels. Sub-stat-blocks get absorbed into the parent spell's body so the file is self-contained.
- **Monsters**: split at H3, not H2. Upstream uses H2 as a group header (`## Black Dragon`) and H3 as the actual stat block (`### Adult Black Dragon`, `### Ancient Black Dragon`, …). H2 splitting would lose Adult/Ancient/Wyrmling/Young as separate files.
- **Animals** merge into `Monsters/` since the rest of the toolchain treats them as creatures.
- **Magic items**: H4 entries scoped under `## Magic Items A–Z`; intro chapters (`Magic Item Rules`, `Cursed Items`, etc.) are collected into `Magic Items/# Magic Items.md`.
- **Names with `/`**: kept in the heading, stripped from filenames (`Antipathy-Sympathy.md`).

## Counts vs upstream README

Upstream advertises "500+ spells, 400+ monsters." The actual SRD 5.2.1 content per the upstream files (and per this fork's split) is **339 spells, 330 monsters**. Numbers reconciled in `SOURCE.md`.

## Attribution & License

This work includes material taken from the **System Reference Document 5.2.1** ("SRD 5.2.1") by Wizards of the Coast LLC, used under the [Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/legalcode) ("CC-BY-4.0").

Markdown conversion of SRD 5.2.1 © **[downfallx](https://github.com/downfallx/dnd-5e-srd-markdown)**, also under CC-BY-4.0. This fork's atomization, splitter, and layout changes are released under the same license.

When using or redistributing, attribute both the original SRD (Wizards of the Coast) and downfallx's markdown conversion.
