#!/usr/bin/env python3
"""
Fetch Megillat Esther from Sefaria API and produce megillah_data.json
with Haman mention annotations for the Purim Soundboard app.
"""

import json, re, time, urllib.request, urllib.error

SEFARIA_API = "https://www.sefaria.org/api/texts/Esther.{}?context=0"

# ── Haman-with-title patterns ──────────────────────────────────────────
# Hebrew patterns for "titled" Haman (Chabad custom: only bang when Haman
# appears with a title/patronymic/epithet).
#
# These cover the main forms found in the Megillah:
#   המן בן המדתא          Haman son of Hammedatha
#   המן האגגי              Haman the Agagite
#   המן בן המדתא האגגי    Haman son of Hammedatha the Agagite
#   המן ... צורר/צרר היהודים  Haman ... enemy of the Jews
#   המן הרע                Haman the wicked (less common epithet)

HE_TITLED_PATTERNS = [
    r'הָמָן[\s֑֖֛֢֣֤֥֦֧֚֔֕֗֙֜֝֞֟֠֡֨֩\u0591-\u05AF]*\s+בֶּן[\s֑֖֛֢֣֤֥֦֧֚֔֕֗֙֜֝֞֟֠֡֨֩\u0591-\u05AF]*[\s\S]*?הַמְּדָתָ[א֑֖֛֢֣֤֥֦֧֚֔֕֗֙֜֝֞֟֠֡֨֩\u0591-\u05AF]*(?:\s+הָאֲגָגִ[י֑֖֛֢֣֤֥֦֧֚֔֕֗֙֜֝֞֟֠֡֨֩\u0591-\u05AF]*)?(?:\s+צֹרֵ[ר֑֖֛֢֣֤֥֦֧֚֔֕֗֙֜֝֞֟֠֡֨֩\u0591-\u05AF]*\s+הַיְּהוּדִ[ים֑֖֛֢֣֤֥֦֧֚֔֕֗֙֜֝֞֟֠֡֨֩\u0591-\u05AF]*)?',
    r'הָמָן[\s\u0591-\u05AF]*\s+הָאֲגָגִ[י\u0591-\u05AF]*',
    r'הָמָן[\s\u0591-\u05AF]*\s+הָרָ[ע\u0591-\u05AF]*',
    r'הָמָן[\s\u0591-\u05AF]*[^.]*?צֹרֵ[ר\u0591-\u05AF]*\s+הַיְּהוּדִ[ים\u0591-\u05AF]*',
]

# Simpler Hebrew pattern for ANY Haman mention
HE_ANY_HAMAN = r'הָמָ[ן\u0591-\u05AF]+'

# English patterns
EN_TITLED_PATTERNS = [
    r'Haman[\s,]+(?:the\s+)?son\s+of\s+Hammedatha(?:\s+the\s+Agagite)?(?:[,\s]+the\s+(?:enemy|adversary)\s+of\s+the\s+Jews)?',
    r'Haman\s+the\s+Agagite',
    r'Haman[,\s]+the\s+(?:enemy|adversary)\s+of\s+the\s+Jews',
    r'Haman\s+the\s+wicked',
]

EN_ANY_HAMAN = r'Haman'


def strip_html(text):
    """Remove HTML tags that Sefaria sometimes includes."""
    return re.sub(r'<[^>]+>', '', text)


def find_haman_mentions(he_text, en_text):
    """Find all Haman mentions in a verse and classify them."""
    mentions = []

    # ── Hebrew titled mentions ──
    he_titled_spans = set()
    for pat in HE_TITLED_PATTERNS:
        for m in re.finditer(pat, he_text):
            he_titled_spans.add((m.start(), m.end()))

    # ── Hebrew all mentions ──
    for m in re.finditer(HE_ANY_HAMAN, he_text):
        # Check if this mention is part of a titled span
        is_titled = any(ts <= m.start() and m.end() <= te for ts, te in he_titled_spans)
        # Find the full titled span if applicable
        if is_titled:
            for ts, te in he_titled_spans:
                if ts <= m.start() and m.end() <= te:
                    he_start, he_end = ts, te
                    break
        else:
            he_start, he_end = m.start(), m.end()

        # Find corresponding English mention
        en_start = en_end = None
        mention_type = "titled" if is_titled else "plain"

        mentions.append({
            "type": mention_type,
            "he_start": he_start,
            "he_end": he_end,
        })

    # Deduplicate Hebrew mentions (titled spans may overlap with plain)
    seen = set()
    deduped = []
    for m in mentions:
        key = (m["he_start"], m["he_end"])
        if key not in seen:
            seen.add(key)
            deduped.append(m)
    mentions = deduped

    # ── English titled mentions ──
    en_titled_spans = set()
    for pat in EN_TITLED_PATTERNS:
        for m in re.finditer(pat, en_text, re.IGNORECASE):
            en_titled_spans.add((m.start(), m.end()))

    # ── English all mentions ──
    en_mentions = []
    for m in re.finditer(EN_ANY_HAMAN, en_text):
        is_titled = any(ts <= m.start() and m.end() <= te for ts, te in en_titled_spans)
        if is_titled:
            for ts, te in en_titled_spans:
                if ts <= m.start() and m.end() <= te:
                    en_start, en_end = ts, te
                    break
        else:
            en_start, en_end = m.start(), m.end()
        en_mentions.append({
            "type": "titled" if is_titled else "plain",
            "en_start": en_start,
            "en_end": en_end,
        })

    # Deduplicate English
    seen = set()
    en_deduped = []
    for m in en_mentions:
        key = (m["en_start"], m["en_end"])
        if key not in seen:
            seen.add(key)
            en_deduped.append(m)
    en_mentions = en_deduped

    # ── Merge Hebrew and English mentions ──
    # They should correspond 1:1 in order of appearance
    merged = []
    for i in range(max(len(mentions), len(en_mentions))):
        entry = {}
        if i < len(mentions):
            entry["type"] = mentions[i]["type"]
            entry["he_start"] = mentions[i]["he_start"]
            entry["he_end"] = mentions[i]["he_end"]
        if i < len(en_mentions):
            # Use English type if it gives more info
            if "type" not in entry:
                entry["type"] = en_mentions[i]["type"]
            elif en_mentions[i]["type"] == "titled":
                entry["type"] = "titled"
            entry["en_start"] = en_mentions[i]["en_start"]
            entry["en_end"] = en_mentions[i]["en_end"]
        if entry:
            merged.append(entry)

    return merged


def fetch_chapter(chapter_num):
    """Fetch a single chapter from Sefaria API."""
    url = SEFARIA_API.format(chapter_num)
    print(f"  Fetching Chapter {chapter_num}...")
    req = urllib.request.Request(url, headers={"User-Agent": "PurimSoundboard/1.0"})
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    he_verses = data.get("he", [])
    en_verses = data.get("text", [])

    verses = []
    for i, (he, en) in enumerate(zip(he_verses, en_verses), 1):
        he = strip_html(he)
        en = strip_html(en)
        haman = find_haman_mentions(he, en)
        verse = {"verse": i, "he": he, "en": en}
        if haman:
            verse["haman"] = haman
        verses.append(verse)

    return {"chapter": chapter_num, "verses": verses}


def main():
    print("Fetching Megillat Esther from Sefaria API...")
    chapters = []
    for ch in range(1, 11):
        chapters.append(fetch_chapter(ch))
        if ch < 10:
            time.sleep(0.5)  # Be nice to the API

    megillah = {"chapters": chapters}

    # Count Haman mentions
    total = 0
    titled = 0
    for ch in chapters:
        for v in ch["verses"]:
            for h in v.get("haman", []):
                total += 1
                if h["type"] == "titled":
                    titled += 1

    print(f"\nDone! {sum(len(c['verses']) for c in chapters)} verses across 10 chapters")
    print(f"Haman mentions: {total} total, {titled} titled (Chabad), {total - titled} plain")

    outpath = "megillah_data.json"
    with open(outpath, "w", encoding="utf-8") as f:
        json.dump(megillah, f, ensure_ascii=False, indent=None, separators=(",", ":"))

    import os
    size_kb = os.path.getsize(outpath) / 1024
    print(f"Wrote {outpath} ({size_kb:.0f} KB)")


if __name__ == "__main__":
    main()
