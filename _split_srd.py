#!/usr/bin/env python3
"""Split SRD 5.2.1 consolidated topic files into atomized 5.1-style layout."""
from __future__ import annotations
import re, shutil, sys
from pathlib import Path

SRC = Path(__file__).parent / "source"
DST = Path(__file__).parent

INVALID = re.compile(r'[<>:"/\\|?*\x00-\x1f]')

def slug(name: str) -> str:
    name = name.strip().replace("–", "-").replace("—", "-")
    name = INVALID.sub("", name)
    return name.strip(". ")

def read(path: Path) -> str:
    return path.read_text(encoding="utf-8").lstrip("﻿")

def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")

HEADER = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)

def parse_sections(text: str):
    """Yield (level, title, start_line_index, end_line_index_exclusive) for every header.
    end is the line index just before the next header of equal-or-shallower level."""
    lines = text.splitlines()
    headers = []
    for i, line in enumerate(lines):
        m = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if m:
            headers.append((len(m.group(1)), m.group(2).strip(), i))
    sections = []
    for idx, (lvl, title, start) in enumerate(headers):
        end = len(lines)
        for jlvl, _, jstart in headers[idx+1:]:
            if jlvl <= lvl:
                end = jstart
                break
        sections.append((lvl, title, start, end, lines))
    return sections

def section_text(sec, drop_header: bool = False) -> str:
    lvl, title, start, end, lines = sec
    body_start = start + 1 if drop_header else start
    return "\n".join(lines[body_start:end]).strip("\n")

def find_section(sections, level: int, title: str):
    for sec in sections:
        if sec[0] == level and sec[1] == title:
            return sec
    return None

def children(sections, parent, level: int):
    """All sections of `level` that fall inside parent's range."""
    plvl, ptitle, pstart, pend, _ = parent
    return [s for s in sections if s[0] == level and pstart < s[2] < pend]

SPELL_SIG = re.compile(r"^_(?:Level\s+\d+|[A-Z][a-z]+\s+Cantrip)\b", re.MULTILINE)

def split_spells():
    """Spells live as H4 after the '## Spell Descriptions' heading. Three wrinkles:
    (1) rogue H2 stat blocks (Otherworldly Steed, Giant Insect, Draconic Spirit)
        sit inside spell scope and break naive parent-scope walks;
    (2) some H4 are sub-stat-block headers inside summoning spells (Animated
        Object, Actions, Bonus Actions, Traits) — not real spells;
    (3) real spells have a signature line right after the H4 like
        `_Level 2 Evocation (Wizard)_` or `_Evocation Cantrip (Wizard)_`.
    Walk all H4s after Spell Descriptions; keep ones whose first non-blank
    body lines contain the signature; absorb the rest into the prior spell."""
    text = read(SRC / "spells.md")
    lines = text.splitlines()
    desc_idx = next((i for i, l in enumerate(lines) if l.startswith("## Spell Descriptions")), None)
    if desc_idx is None:
        sys.exit("could not find Spell Descriptions section")
    h4_idxs = [i for i, l in enumerate(lines[desc_idx:], start=desc_idx) if l.startswith("#### ")]
    h4_idxs.append(len(lines))

    def is_spell(start: int, end: int) -> bool:
        head = "\n".join(lines[start+1 : min(start+8, end)])
        return bool(SPELL_SIG.search(head))

    spells = []
    i = 0
    while i < len(h4_idxs) - 1:
        start, nxt = h4_idxs[i], h4_idxs[i+1]
        if is_spell(start, nxt):
            end = nxt
            j = i + 1
            while j < len(h4_idxs) - 1 and not is_spell(h4_idxs[j], h4_idxs[j+1]):
                end = h4_idxs[j+1]
                j += 1
            name = lines[start][5:].strip()
            body = "\n".join(lines[start+1:end]).strip("\n")
            spells.append((name, body))
            i = j
        else:
            i += 1

    for name, body in spells:
        write(DST / "Spells" / f"{slug(name)}.md", f"# {name}\n\n{body}")
    print(f"  spells: {len(spells)}")

def split_monsters_az():
    text = read(SRC / "monsters-A-Z.md")
    secs = parse_sections(text)
    count = 0
    for sec in secs:
        if sec[0] != 3:
            continue
        name = sec[1]
        body = section_text(sec, drop_header=True)
        write(DST / "Monsters" / f"{slug(name)}.md", f"# {name}\n\n{body}")
        count += 1
    print(f"  monsters: {count}")

def split_animals():
    text = read(SRC / "animals.md")
    secs = parse_sections(text)
    count = 0
    for sec in secs:
        if sec[0] != 2:
            continue
        name = sec[1]
        body = section_text(sec, drop_header=True)
        write(DST / "Monsters" / f"{slug(name)}.md", f"# {name}\n\n{body}")
        count += 1
    print(f"  animals: {count}")

def split_magic_items():
    text = read(SRC / "magic-items.md")
    secs = parse_sections(text)
    parent = None
    for sec in secs:
        if sec[0] == 2 and "Magic Items A" in sec[1]:
            parent = sec
            break
    if not parent:
        sys.exit("could not find Magic Items A-Z section")
    count = 0
    for sec in children(secs, parent, 4):
        name = sec[1]
        body = section_text(sec, drop_header=True)
        write(DST / "Magic Items" / f"{slug(name)}.md", f"# {name}\n\n{body}")
        count += 1

    intro_lines = []
    plvl, ptitle, pstart, pend, lines = parent
    for sec in secs:
        if sec[0] == 2 and sec[2] < pstart:
            intro_lines.append(section_text(sec))
    if intro_lines:
        write(DST / "Magic Items" / "# Magic Items.md",
              "# Magic Items\n\n" + "\n\n".join(intro_lines))
    print(f"  magic items: {count}")

def split_classes():
    text = read(SRC / "classes.md")
    secs = parse_sections(text)
    count = 0
    for sec in secs:
        if sec[0] != 2:
            continue
        name = sec[1]
        body = section_text(sec, drop_header=True)
        write(DST / "Classes" / f"{slug(name)}.md", f"# {name}\n\n{body}")
        count += 1
    print(f"  classes: {count}")

def split_equipment():
    text = read(SRC / "equipment.md")
    secs = parse_sections(text)
    count = 0
    for sec in secs:
        if sec[0] != 2:
            continue
        name = sec[1]
        body = section_text(sec, drop_header=True)
        write(DST / "Equipment" / f"{slug(name)}.md", f"# {name}\n\n{body}")
        count += 1
    print(f"  equipment topics: {count}")

def split_origins():
    text = read(SRC / "character-origins.md")
    secs = parse_sections(text)
    backgrounds = find_section(secs, 2, "Character Backgrounds")
    species = find_section(secs, 2, "Character Species")

    BG_NAMES = {"Acolyte", "Criminal", "Sage", "Soldier"}
    SPECIES_NAMES = {"Dragonborn", "Dwarf", "Elf", "Gnome", "Goliath",
                     "Halfling", "Human", "Orc", "Tiefling"}

    bg_count = 0
    if backgrounds:
        intro_end = None
        for sec in children(secs, backgrounds, 4):
            if sec[1] in BG_NAMES:
                intro_end = sec[2] if intro_end is None else intro_end
                body = section_text(sec, drop_header=True)
                write(DST / "Backgrounds" / f"{slug(sec[1])}.md", f"# {sec[1]}\n\n{body}")
                bg_count += 1
        plvl, _, pstart, pend, lines = backgrounds
        end = intro_end if intro_end else pend
        intro_body = "\n".join(lines[pstart+1:end]).strip("\n")
        if intro_body:
            write(DST / "Backgrounds" / "# Character Backgrounds.md",
                  f"# Character Backgrounds\n\n{intro_body}")

    sp_count = 0
    if species:
        intro_end = None
        for sec in children(secs, species, 4):
            if sec[1] in SPECIES_NAMES:
                intro_end = sec[2] if intro_end is None else intro_end
                body = section_text(sec, drop_header=True)
                write(DST / "Species" / f"{slug(sec[1])}.md", f"# {sec[1]}\n\n{body}")
                sp_count += 1
        plvl, _, pstart, pend, lines = species
        end = intro_end if intro_end else pend
        intro_body = "\n".join(lines[pstart+1:end]).strip("\n")
        if intro_body:
            write(DST / "Species" / "# Character Species.md",
                  f"# Character Species\n\n{intro_body}")

    print(f"  backgrounds: {bg_count}, species: {sp_count}")

def split_topic(src_name: str, dst_dir: str):
    text = read(SRC / src_name)
    secs = parse_sections(text)
    count = 0
    for sec in secs:
        if sec[0] != 2:
            continue
        name = sec[1]
        body = section_text(sec, drop_header=True)
        write(DST / dst_dir / f"{slug(name)}.md", f"# {name}\n\n{body}")
        count += 1
    print(f"  {dst_dir}: {count}")

def copy_whole(src_name: str, dst_name: str):
    text = read(SRC / src_name)
    write(DST / dst_name, text.rstrip())
    print(f"  {dst_name}: 1 file")

ATOMIZED_DIRS = (
    "Spells", "Monsters", "Magic Items", "Classes",
    "Species", "Backgrounds", "Equipment", "Gameplay", "Gamemastering",
)
ATOMIZED_FILES = ("Feats.md", "Character Creation.md", "Rules Glossary.md")

def main():
    for d in ATOMIZED_DIRS:
        p = DST / d
        if p.exists():
            shutil.rmtree(p)
    for f in ATOMIZED_FILES:
        p = DST / f
        if p.exists():
            p.unlink()

    print("splitting…")
    split_spells()
    split_monsters_az()
    split_animals()
    split_magic_items()
    split_classes()
    split_equipment()
    split_origins()
    split_topic("playing-the-game.md", "Gameplay")
    split_topic("gameplay-toolbox.md", "Gamemastering")
    copy_whole("feats.md", "Feats.md")
    copy_whole("character-creation.md", "Character Creation.md")
    copy_whole("rules-glossary.md", "Rules Glossary.md")

    print(f"\ndone → {DST}")

if __name__ == "__main__":
    main()
