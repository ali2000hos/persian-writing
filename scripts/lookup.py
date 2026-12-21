#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""lookup.py - list term and idiom CANDIDATES that occur in a source text.

From persian-skill by Mojtaba Alehosseini (MIT): https://github.com/Mojtaba-Alehosseini/persian-skill
See THIRD_PARTY_NOTICES.md. Reference: references/lexicon.md.

Scans a source text against the bundled banks and prints only the entries that occur, each with
the sense it is right for. These are candidates, not orders: use one only where its sense fits the
source. The banks themselves never enter model context; only the few matching rows do.

USAGE
    python lookup.py source.txt                 # English source -> candidates
    python lookup.py --reverse source_fa.txt    # Persian source -> match the Persian column
    python lookup.py --json source.txt

TSV format (data/*.tsv): EN <TAB> FA <TAB> SENSE <TAB> NOTE <TAB> MATCH; '#' lines are comments.
    FA alternatives are separated by " / ". SENSE says when the row applies. MATCH (optional) is a
    regular expression used instead of EN to find the phrase (case-insensitive).
"""
import argparse
import json
import os
import re
import sys

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
BANKS = [("idioms", "idioms.tsv"), ("glossary", "glossary.tsv")]
TITLES = {"idioms": "IDIOMS", "glossary": "TERMS"}
PL = "ء-يٮ-ەۺ-ۼۿ"

IRREGULAR = {
    "be": "be|is|are|was|were|been|being", "beat": "beat|beats|beaten|beating", "bite": "bite|bites|bit|bitten|biting",
    "break": "break|breaks|broke|broken|breaking", "bring": "bring|brings|brought|bringing",
    "catch": "catch|catches|caught|catching", "come": "come|comes|came|coming", "cost": "cost|costs|costing",
    "cut": "cut|cuts|cutting", "do": "do|does|did|done|doing", "draw": "draw|draws|drew|drawn|drawing",
    "fall": "fall|falls|fell|fallen|falling", "feel": "feel|feels|felt|feeling", "find": "find|finds|found|finding",
    "get": "get|gets|got|gotten|getting", "give": "give|gives|gave|given|giving", "go": "go|goes|went|gone|going",
    "hang": "hang|hangs|hung|hanging", "have": "have|has|had|having", "hit": "hit|hits|hitting",
    "hold": "hold|holds|held|holding", "keep": "keep|keeps|kept|keeping", "know": "know|knows|knew|known|knowing",
    "leave": "leave|leaves|left|leaving", "let": "let|lets|letting", "lose": "lose|loses|lost|losing",
    "make": "make|makes|made|making", "meet": "meet|meets|met|meeting", "pay": "pay|pays|paid|paying",
    "put": "put|puts|putting", "run": "run|runs|ran|running", "say": "say|says|said|saying",
    "see": "see|sees|saw|seen|seeing", "sell": "sell|sells|sold|selling", "send": "send|sends|sent|sending",
    "set": "set|sets|setting", "speak": "speak|speaks|spoke|spoken|speaking", "spill": "spill|spills|spilled|spilt|spilling",
    "stand": "stand|stands|stood|standing", "take": "take|takes|took|taken|taking", "tell": "tell|tells|told|telling",
    "think": "think|thinks|thought|thinking", "throw": "throw|throws|threw|thrown|throwing",
}
POSSESSIVE = r"(?:my|your|his|her|its|our|their|one's|someone's|[a-z]+'s)"


def load(fname):
    """Rows as (en, fa, sense, note, match)."""
    path = os.path.join(DATA, fname)
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            parts = [p.strip() for p in line.split("\t")] + ["", "", ""]
            if parts[0] and parts[1]:
                rows.append(tuple(parts[:5]))
    return rows


def _verb_forms(v):
    if v in IRREGULAR:
        return IRREGULAR[v]
    stem = v[:-1] if v.endswith("e") else v
    return "|".join([v, v + "s", v + "es", stem + "ed", stem + "ing"])


def en_pattern(phrase, idiom=False, match=""):
    if match:
        return re.compile(match, re.IGNORECASE)
    words = phrase.split()
    if len(words) == 1 and words[0].isupper():
        return re.compile(r"\b" + re.escape(words[0]) + r"s?\b")      # acronyms: exact case (AI, not aid)
    parts = []
    for i, w in enumerate(words):
        lw = w.lower()
        if lw in ("my", "your", "his", "her", "their", "our", "one's", "someone's"):
            parts.append(POSSESSIVE)
        elif idiom and i == 0 and len(words) > 1:
            parts.append("(?:" + _verb_forms(lw) + ")")
        elif i == len(words) - 1 and not idiom and len(w) > 2:
            parts.append(re.escape(lw) + "(?:s|es)?")                  # nouns: plural only, never -ed/-ing
        else:
            parts.append(re.escape(lw))
    return re.compile(r"\b" + r"\s+".join(parts) + r"\b", re.IGNORECASE)


def _normalize_en(text):
    return re.sub(r"\s+", " ", text.replace("’", "'").replace("‘", "'"))


def find_en(rows, text, idiom=False):
    """Rows whose English occurs in text. A lowercase entry does not match a capitalised word in
    mid-sentence: that is usually a name (Hamed is not ham)."""
    t = _normalize_en(text)
    hits = []
    for row in rows:
        pat = en_pattern(row[0], idiom, row[4] if len(row) > 4 else "")
        for m in pat.finditer(t):
            word = m.group(0)
            if row[0][:1].islower() and word[:1].isupper() and not word.isupper():
                before = t[:m.start()].rstrip()
                if before and before[-1] not in ".!?\"'“:" and m.start() > 0:
                    continue
            hits.append(row)
            break
    return hits


def _normalize_fa(text):
    text = text.translate(str.maketrans({"ي": "ی", "ك": "ک", "‌": " "}))
    text = re.sub("[ً-ْٰ]", "", text)
    return re.sub(r"\s+", " ", text)


def find_fa(rows, text):
    """Reverse mode: match the Persian column as whole words. Single short words are skipped:
    «رسید» is also a verb and «آلو» is inside «آلوده»."""
    t = _normalize_fa(text)
    hits = []
    for row in rows:
        for alt in row[1].split("/"):
            a = _normalize_fa(alt.strip())
            if not a or (" " not in a and len(a) < 6):
                continue
            pat = re.escape(a).replace("…", r"\S+(?: \S+){0,3}?").replace(r"\…", r"\S+(?: \S+){0,3}?")
            if re.search("(?<![" + PL + "])" + pat + "(?![" + PL + "])", t):
                hits.append(row)
                break
    return hits


def dedup(hits):
    seen, out = set(), []
    for h in hits:
        if h[0] not in seen:
            seen.add(h[0])
            out.append(h)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description="List term and idiom candidates that occur in a source text.")
    p.add_argument("--reverse", action="store_true", help="Persian source: match the Persian column")
    p.add_argument("--json", action="store_true")
    p.add_argument("file", nargs="?", default="-")
    a = p.parse_args(argv)
    try:
        if a.file == "-":
            text = sys.stdin.buffer.read().decode("utf-8-sig")
        else:
            with open(a.file, encoding="utf-8-sig") as fh:
                text = fh.read()
    except (OSError, UnicodeDecodeError) as e:
        print("lookup: cannot read %s as UTF-8 (%s)" % (a.file, e.__class__.__name__), file=sys.stderr)
        return 2

    result = {}
    for label, fname in BANKS:
        rows = load(fname)
        hits = find_fa(rows, text) if a.reverse else find_en(rows, text, idiom=(label == "idioms"))
        result[label] = dedup(hits)

    if a.json:
        print(json.dumps({k: [{"en": r[0], "fa": r[1], "sense": r[2], "note": r[3]} for r in v]
                          for k, v in result.items()}, ensure_ascii=False, indent=2))
        return 0
    total = sum(len(v) for v in result.values())
    if not total:
        print("(no term or idiom candidates found in the source)")
        return 0
    out = ["# Term candidates (%d). Use one only where its sense fits the source.\n" % total]
    for label, _ in BANKS:
        if result[label]:
            out.append("## " + TITLES[label])
            for e, f, s, n, *_ in result[label]:
                out.append("- %s  ->  %s%s%s" % (e, f, ("   [sense: " + s + "]" if s else ""),
                                                  ("   (" + n + ")" if n else "")))
            out.append("")
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
