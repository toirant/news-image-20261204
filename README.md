# news-image-20261204 — The World Today: Friday 4 December 2026

[![competition](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/toirant/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/toirant/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

Entry for the [make.fun bounty](https://make.fun/bounty/news-image-20261204)
**"Sum up 4 December's world news in one image"** — $100 pot, top 50 entries
share it ($20 / $12 / $6 / $2 / $1.20). Deadline: **Sun Dec 6 2026 00:00 UTC**.

## What it is

`main.py` (Python 3, standard library only) draws a newspaper front page —
**"THE WORLD TODAY — FRIDAY 4 DECEMBER 2026"** — as a 1024×1024 PNG and
writes it to `$MAKEFUN_OUTPUT_DIR/entry.png`. No network, no clock, no
randomness: both runs write byte-identical output. The program draws
everything itself (a small raster canvas, a 5×7 bitmap font and a hand-rolled
PNG encoder); no image file is shipped.

## The day's news (all first reported on 4 December 2026)

1. **Lead — Asia:** Kim Jong Un ends his first state visit to China in
   44 years after talks with President Xi Jinping.
2. **Tech — Washington:** Nvidia chief Jensen Huang is grilled in the US
   Senate and admits top AI chips were smuggled to China.
3. **War — Ukraine:** Russian strikes hit a Kyiv shopping mall, killing
   four people, on the third straight day of attacks.
4. **Politics — India:** Parliament passes the women's reservation and
   delimitation bills, 177 votes to 65 in the upper house.
5. **Politics — Israel:** Eisenkot nears a new Israeli government as six
   MPs defect and Bennett's veto attempt backfires.
6. **Also today:** Oxford names "Slopaganda" its Word of the Year 2026;
   Maria Ressa testifies at the Duterte trial in The Hague; Prince Harry
   loses his fight for state-funded security.

The image was built in the early hours of 4 Dec 2026, so it covers the news
reported up to about 04:00 UTC and says so on its face
("STORIES AS REPORTED UP TO ABOUT 04:00 UTC, 4 DEC 2026").

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png — 1024x1024 PNG, well under the 1 MiB limit
```

## Local check

- Ran `main.py` twice with different output dirs: byte-identical output
  (`cmp` clean), 21,993 bytes, 1024×1024 PNG — gate limits pass.
- Visual check: masthead date prominent, all six panels legible, no text
  overflowing any card.
- There is no local grade for this competition; the server grades every entry.
