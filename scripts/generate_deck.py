#!/usr/bin/env python3
"""Batch generator for all 250 JRUCS Arabian Nights tarot-sized muraqqa folio cards.

Uses `/Users/ben/.local/bin/gemini-api image` (gemini-nano-banana-3) with:
  - Image 1: The faction's finalized slim-margin muraqqa tarot prototype (locks border, unwan, typography, pips)
  - Image 2 (optional): The card's authentic public domain Edmund Dulac plate (for the 88 Dulac-anchored cards)

Resumable by default (skips existing renders unless --overwrite is passed).
"""

import argparse
import concurrent.futures
import json
import os
import re
import subprocess
import sys
import time

REPO = "/Users/ben/antigravity/arabian-nights"
GEMINI_API = "/Users/ben/.local/bin/gemini-api"
OUT_ROOT = os.path.join(REPO, "renders", "cards")

FACTION_SPECS = {
    "court": {
        "file": "court.json",
        "name": "Abbasid Court",
        "symbol": "۞",
        "pip_desc": "hand-painted 8-pointed gold-and-lapis Rub el Hizb star(s)",
        "style_ref": "renders/tarot-slim/crt-031-scheherazade-slim.jpg",
        "margin": "slim (~6% width) gold-sprinkled ivory (zar-afshan) outer margin with beaten gold-leaf flecks and fine lapis-and-gold double jadwal hairline",
        "unwan": "open-top lapis blue, crimson, and burnished-gold Persian floral palace unwan crown + lobed pointed ogee arch",
        "ink": "burnished gold and lapis calligraphic serif title; warm sepia-black ink on faint ruled ivory vellum",
        "divider": "tiny gilded floral flourish",
    },
    "jinn": {
        "file": "jinn.json",
        "name": "Smokeless Fire",
        "symbol": "✹",
        "pip_desc": "hand-painted copper-gold radiant sunburst star(s)",
        "style_ref": "renders/tarot-slim/jin-036-genie-slim.jpg",
        "margin": "slim (~6% width) antique verdigris turquoise Samarqand paper (kaghaz-i firuzah) outer margin with delicate gold-ink tash'ir cloud tracery and fine gold-and-turquoise jadwal hairline",
        "unwan": "open-top verdigris turquoise and molten copper-gold sunburst/cloud Persian unwan crown + flame-scalloped pointed Islamic arch",
        "ink": "molten copper-gold and turquoise calligraphic serif title; warm sepia-black ink on faint ruled smoke-burnished ivory-ochre vellum",
        "divider": "tiny gilded flame flourish",
    },
    "voyagers": {
        "file": "voyagers.json",
        "name": "Voyagers & Merchants",
        "symbol": "⎈",
        "pip_desc": "hand-painted cobalt-and-gold ship's helm compass wheel(s)",
        "style_ref": "renders/tarot-slim/voy-035-roc-slim.jpg",
        "margin": "slim (~6% width) honey-ochre Ottoman Portolan sea-chart (kharita) outer margin with fine cobalt and vermilion compass degree ticks and crisp cobalt-and-gold jadwal hairline",
        "unwan": "open-top gilded brass astrolabe and rolling cobalt-wave unwan crown + scalloped maritime ogee arch",
        "ink": "deep cobalt blue and saffron-gold calligraphic serif title; warm sepia-black ink on faint ruled sun-bleached chart vellum",
        "divider": "tiny gilded compass-wave flourish",
    },
    "thieves": {
        "file": "thieves.json",
        "name": "Bazaar & Forty Thieves",
        "symbol": "⚷",
        "pip_desc": "hand-painted antique crimson-and-gold skeleton key(s)",
        "style_ref": "renders/tarot-slim/thv-027-morgiana-slim.jpg",
        "margin": "slim (~6% width) 16th-century Persian/Ottoman hand-marbled ebru paper outer margin in swirling terracotta crimson, burnt sienna, ochre-gold, and night-indigo with crisp gold-and-crimson jadwal hairline",
        "unwan": "open-top crimson, night-indigo, and gold geometric zellige tilework unwan crowned by a tiny glowing hanging bazaar lantern and crossed keys + Moorish horseshoe keyhole arch",
        "ink": "deep crimson-terracotta and burnished gold calligraphic serif title; warm sepia-black ink on faint ruled lantern-warmed sandstone vellum",
        "divider": "tiny gilded dagger-key flourish",
    },
    "cursed": {
        "file": "cursed.json",
        "name": "Maghrebi & Cursed Realms",
        "symbol": "◈",
        "pip_desc": "hand-painted nested obsidian-violet and silver diamond-eye talisman(s)",
        "style_ref": "renders/tarot-slim/crs-032-queen-ebony-slim.jpg",
        "margin": "slim (~6% width) weathered nocturnal Maghrebi Blue Quran indigo-violet dyed vellum outer margin with tarnished silver geometric knots and fine silver-and-malachite jadwal hairline",
        "unwan": "open-top obsidian-violet, malachite-emerald, and tarnished silver thorny arabesque unwan + dark pointed Maghrebi arch",
        "ink": "deep obsidian-violet and tarnished silver calligraphic serif title; dark sepia ink on faint ruled pale moonlit ash-vellum",
        "divider": "tiny silver-emerald diamond-eye flourish",
    },
}


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60]


def format_cost_desc(card: dict, spec: dict) -> str:
    cost = (card.get("cost") or "").strip()
    sym = spec["symbol"]
    if card["type"] == "Realm":
        if "Crossroads" in (card.get("subtype") or ""):
            return f"the two faction symbols produced by this Crossroads Realm ({card['text']})"
        return f"a single {spec['pip_desc']} ({sym})"
    if not cost:
        return "0"
    m = re.match(r"^(\d*)(.*)$", cost)
    num, pips = m.group(1), m.group(2)
    pip_count = len(pips)
    parts = []
    if num:
        parts.append(f'the numeral "{num}"')
    if pip_count:
        parts.append(f"{pip_count} {spec['pip_desc']} ({pips})")
    return " followed cleanly to its right by ".join(parts)


def format_bottom_right(card: dict) -> str:
    subtype = (card.get("subtype") or "").strip()
    ctype = card["type"]
    if ctype == "Realm":
        label = f"{subtype} Realm" if subtype and subtype != "Core" else "Realm"
    elif ctype == "Tale":
        label = "Instant Tale" if subtype == "Instant" else "Tale"
    elif ctype == "Relic":
        label = f"{subtype} Relic" if subtype else "Relic"
    else:
        label = f"{subtype} {ctype}" if subtype and ctype not in subtype else (subtype or ctype)
    if card.get("power") is not None and card.get("health") is not None:
        return f"{label} — {card['power']}/{card['health']}"
    return label


def build_prompt(card: dict, spec: dict, has_dulac: bool) -> str:
    clean_flavor = str(card.get("flavor") or "").strip().strip('"“”')
    cost_desc = format_cost_desc(card, spec)
    bottom_right = format_bottom_right(card)

    ref_instructions = (
        "Match Image 1's EXACT tarot-sized antique muraqqa folio layout, slim (~6% width) full-bleed outer margin, "
        "jadwal hairline, open-top unwan crown, arch proportions, bare ruled parchment text area, and hand-lettered sepia calligraphy."
    )
    if has_dulac:
        art_instructions = (
            f"CENTRAL MINIATURE (inside the arch): Faithfully adapt and integrate the composition, characters, palette, "
            f"and Edmund Dulac watercolor painting from Image 2 into the central pointed arch miniature, seamlessly framed "
            f"within Image 1's architectural arch and side bands. Scene context: {card['art_brief']}"
        )
    else:
        art_instructions = (
            f"CENTRAL MINIATURE (inside the arch): Paint an original Edmund Dulac (1907–1914) watercolor and delicate sepia-ink "
            f"miniature depicting: {card['art_brief']}"
        )

    crossroads_note = ""
    if "Crossroads" in (card.get("subtype") or ""):
        crossroads_note = (
            "\nCROSSROADS DUAL REALM NOTE: Subtly weave ornamental accents from both factions referenced in the rules text "
            "into the unwan crown and slim outer margin."
        )

    return f"""Flat overhead 9:16 full-bleed antique Persian/Islamic muraqqa illuminated manuscript folio card for "{card['name']}" ({spec['name']} — {card['id']}), edge-to-edge bleed with zero drop shadows, zero rounded-corner white margins, and zero modern digital card UI.

STYLE & LAYOUT REFERENCE: {ref_instructions}
- Slim outer muraqqa margin: {spec['margin']}.
- Unwan & arch: {spec['unwan']}.
- Typography: {spec['ink']}.{crossroads_note}

TITLE (directly on bare aged vellum below the unwan, no box):
{card['name']}

{art_instructions}

LOWER TEXT (written verbatim in crisp, legible antique sepia-black calligraphic serif ink directly on faint hand-drawn ruled lines over bare aged vellum — NO text box):
{card['text']}

FLAVOR QUOTE (below a {spec['divider']} divider, in smaller italic sepia ink):
"{clean_flavor}"

BOTTOM MARGIN (directly on the lower inner vellum):
- Bottom-left: {cost_desc}
- Bottom-right: {bottom_right}
"""


def render_one(card: dict, size: str, overwrite: bool, dry_run: bool, retries: int = 3):
    spec = FACTION_SPECS[card["faction"]]
    out_dir = os.path.join(OUT_ROOT, card["faction"])
    os.makedirs(out_dir, exist_ok=True)
    fname = f"{card['id'].lower()}-{slugify(card['name'])}.jpg"
    out_path = os.path.join(out_dir, fname)

    if not overwrite and os.path.isfile(out_path) and os.path.getsize(out_path) > 10_000:
        return (card["id"], "SKIP", out_path)

    style_ref = os.path.join(REPO, spec["style_ref"])
    has_dulac = card["art_source"] != "generate"
    dulac_ref = os.path.join(REPO, card["art_source"]) if has_dulac else None

    prompt = build_prompt(card, spec, has_dulac)
    cmd = [
        GEMINI_API, "image", prompt,
        "-m", "gemini-nano-banana-3",
        "-i", style_ref,
        "--aspect-ratio", "9:16",
        "--image-size", size,
        "--output-mime-type", "image/jpeg",
        "--out", out_path,
    ]
    if dulac_ref:
        cmd.extend(["-i", dulac_ref])

    if dry_run:
        return (card["id"], "DRY", f"{fname} (refs: 1 + {'dulac' if has_dulac else 'prompt-only'})")

    for attempt in range(retries):
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0 and os.path.isfile(out_path):
            return (card["id"], "OK", out_path)
        err = (res.stderr or res.stdout or "").strip()
        if any(tok in err for tok in ("429", "503", "UNAVAILABLE", "RESOURCE_EXHAUSTED")) and attempt < retries - 1:
            time.sleep(5 * (attempt + 1))
            continue
        return (card["id"], "FAIL", err[:240])
    return (card["id"], "FAIL", "exhausted retries")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--faction", default="all", choices=["all", *FACTION_SPECS.keys()])
    ap.add_argument("--ids", default="", help="Comma-separated card IDs to generate (e.g. CRT-001,JIN-037)")
    ap.add_argument("--limit", type=int, default=0, help="Max cards to process (0 = all)")
    ap.add_argument("--workers", type=int, default=4, help="Parallel generation workers")
    ap.add_argument("--size", default="2K", help="Image size (1K, 2K, 4K)")
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    factions = list(FACTION_SPECS.keys()) if args.faction == "all" else [args.faction]
    id_filter = {x.strip().upper() for x in args.ids.split(",") if x.strip()} if args.ids else None

    queue = []
    for fac in factions:
        cards = json.load(open(os.path.join(REPO, "cards", FACTION_SPECS[fac]["file"]), encoding="utf-8"))
        for c in cards:
            if id_filter and c["id"].upper() not in id_filter:
                continue
            queue.append(c)

    if args.limit > 0:
        queue = queue[:args.limit]

    print(f"Processing {len(queue)} card(s) with {args.workers} worker(s) at {args.size}...")
    ok = skip = fail = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(render_one, c, args.size, args.overwrite, args.dry_run) for c in queue]
        for fut in concurrent.futures.as_completed(futs):
            cid, status, info = fut.result()
            if status == "OK":
                ok += 1
            elif status == "SKIP":
                skip += 1
            elif status == "FAIL":
                fail += 1
            print(f"[{status:4s}] {cid}: {info}", flush=True)

    print(f"\nDone: OK={ok}, SKIP={skip}, FAIL={fail}")
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
