# Arabian Nights

A 5-faction collectible/expandable card game drawn from *One Thousand and One Nights*, illustrated in the unified Golden Age watercolor style of **Edmund Dulac** (1907–1914).

## Format

- **250 unique cards** — **50 unique cards per faction** across 5 factions.
- **Playable out of the box:** Each 50-card faction deck is a complete, ready-to-play singleton deck.
- **Constructed deckbuilding:** Build custom 50-card decks by combining factions and/or running multiples (up to **3 copies** of standard cards; **1 copy** of **Legendary** cards).
- **Dual Win Condition:** Start at **10 Life** and **0 Renown**. Win by reducing your opponent to **0 Life** *or* reaching **10 Renown**.

See [`docs/rules.md`](docs/rules.md) for the full game structure, turn sequence, keywords, and 50-card faction template, and [`docs/art-direction.md`](docs/art-direction.md) for the **Tarot Open *Unwan* + Slim *Muraqqa* Margin** visual spec.

---

## The Five Factions

| Faction | Symbol | Core Identity | Primary Win Path |
| :--- | :---: | :--- | :--- |
| **Abbasid Court** | `۞` | Law, intrigue, card draw (*Storytelling*), protection, royal decrees | Renown & Control |
| **Smokeless Fire (Jinn)** | `✹` | Massive spirits, *Wishes*, binding pacts, elemental burn | Life & Explosive Combos |
| **Voyagers & Merchants** | `⎈` | High-seas adventure, Treasure/ramp, evasion (*Flying*), Relics | Renown & Evasive Tempo |
| **Bazaar & Forty Thieves** | `⚷` | Fast aggro, *Disguise* (face-down ambushes), theft, traps | Fast 10-Life Aggro |
| **Maghrebi & Cursed Realms** | `◈` | Hard removal, *Petrify*, curses, graveyard/ruin recursion | Attrition & Lockdown |

---

## Card Types

1. **Realms** — Iconic locations played once per turn; tap for faction influence (`۞ ✹ ⎈ ⚷ ◈`) and passive location effects.
2. **Characters** — Mortals, Jinn, and wondrous beasts with **Power / Health** stats (scaled for 10 Life).
3. **Relics** — Legendary artifacts (*The Wonderful Lamp*, *Seal of Solomon*, *Flying Carpet*, *Thirty-Seven Oil Jars*).
4. **Tales** — One-shot events, wishes, ambushes, and curses.

---

## Art Direction & Public Domain Sources

All 250 cards share the luminous watercolor and Persian-miniature aesthetic of **Edmund Dulac**—combining **109 public domain Dulac plates** (~22 anchor cards per faction) with custom illustrations generated in Dulac's style for the remaining ~141 cards.

```text
arabian-nights/
├── README.md
├── docs/
│   └── rules.md
└── sources/
    ├── texts/          (7 Project Gutenberg editions, ~1.03M words)
    └── art/
        ├── dulac/          (60 plates — Stories from the Arabian Nights, 1907)
        ├── dulac-sinbad/   (36 plates — Sinbad the Sailor & Other Stories, 1910/1914)
        ├── dulac-badoura/  (13 plates — Princess Badoura, 1913)
        ├── parrish/        (14 plates — reference archive)
        ├── bull/           (18 plates — reference archive)
        └── winter/         (15 plates — reference archive)
```

All source texts and plates in `sources/` were published prior to 1924 (1838–1914) and are in the public domain in the United States. Full provenance is recorded in `sources/texts/manifest.json` and `sources/art/manifest.json`.
