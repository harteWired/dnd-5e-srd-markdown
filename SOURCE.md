# SRD 5.2.1 — Provenance and Splitter Notes

This is the **System Reference Document 5.2.1**, corresponding to the **2024 revision** of D&D 5e (XPHB, XMM, XDMG). Confirmed to include 2024-only mechanics (Weapon Mastery, Epic Boons, Heroic Inspiration, revised species/backgrounds split).

## Provenance

- Upstream source: [downfallx/dnd-5e-srd-markdown](https://github.com/downfallx/dnd-5e-srd-markdown) commit `1b4b99dcb786cdd1a2fb26f8acec1551191f1ca4` (2026-01-09)
- License: [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/legalcode)
- Upstream license declaration: "material taken from the System Reference Document 5.2.1 ('SRD 5.2.1') by Wizards of the Coast LLC"

## Layout decision

Upstream ships 13 large topic files (`spells.md` is 319 KB, `classes.md` 292 KB, etc.). This fork preserves those originals in `source/` and additionally writes an atomized one-file-per-entry layout at the repo root. See `README.md` for rationale.

## Splitter

`_split_srd.py` is the deterministic splitter — re-runnable, idempotent. It only touches the atomized output paths (`Spells/`, `Monsters/`, etc.); it does not modify `source/`, `LICENSE`, `README.md`, or any other repo file.

### Per-file rules

| File | Output | Rule |
|------|--------|------|
| `source/spells.md` | `Spells/<Name>.md` | H4 entries after `## Spell Descriptions`, filtered by signature-line heuristic |
| `source/monsters-A-Z.md` | `Monsters/<Name>.md` | H3 entries (H2 is the group header) |
| `source/animals.md` | `Monsters/<Name>.md` | H2 entries, merged into the same dir |
| `source/magic-items.md` | `Magic Items/<Name>.md` | H4 entries scoped under `## Magic Items A–Z` |
| `source/classes.md` | `Classes/<Class>.md` | H2 entries |
| `source/equipment.md` | `Equipment/<Topic>.md` | H2 entries (topic files, not atomized further) |
| `source/character-origins.md` | `Species/<Name>.md` + `Backgrounds/<Name>.md` | H4 entries matching known species/background names |
| `source/playing-the-game.md` | `Gameplay/<Topic>.md` | H2 entries |
| `source/gameplay-toolbox.md` | `Gamemastering/<Topic>.md` | H2 entries |
| `source/feats.md` | `Feats.md` | Copied whole — small enough |
| `source/character-creation.md` | `Character Creation.md` | Copied whole |
| `source/rules-glossary.md` | `Rules Glossary.md` | Copied whole — glossary is intentionally one file |

### Spell signature heuristic

Upstream `spells.md` has three rough patches the splitter has to handle:

1. **Rogue H2 stat blocks** — `Otherworldly Steed`, `Giant Insect`, `Draconic Spirit` are at H2 instead of nested under their parent spell's H4. They sit inside the spell-list scope and break naive parent-scope walks.
2. **Sub-stat-block H4s inside summon spells** — e.g. `#### Animated Object`, `#### Actions`, `#### Bonus Actions`, `#### Traits` appear at H4 but are not spells. They belong inside their parent spell's body.
3. **Real spells have a recognizable signature line** — the line right after the H4 starts with `_Level N <School> (...)_` or `_<School> Cantrip (...)_`.

The splitter walks every H4 after `## Spell Descriptions`. For each, it checks the first 7 lines of body text against `^_(?:Level\s+\d+|[A-Z][a-z]+\s+Cantrip)\b`. If matched, it's a spell. If not, the H4 (and its content) gets absorbed into the previous spell's body, preserving the stat block as part of the spell file.

Result: 339 spell files, with all sub-stat-blocks correctly attached to their parent spells (e.g. `Animate Objects.md` includes the Animated Object stat block, `Find Steed.md` includes Otherworldly Steed).

## Counts

| Category | Count |
|----------|-------|
| Spells | 339 |
| Monsters (creatures + animals) | 330 |
| Magic items | 261 (260 items + 1 intro) |
| Classes | 12 |
| Species | 10 (9 species + 1 intro) |
| Backgrounds | 5 (4 backgrounds + 1 intro) |
| Equipment topics | 14 |
| Gameplay topics | 9 |
| Gamemastering topics | 9 |

Upstream's README claim of "500+ spells, 400+ monsters" is inflated relative to what the actual files contain. SRD 5.2.1 has 339 spells and 330 stat blocks.
