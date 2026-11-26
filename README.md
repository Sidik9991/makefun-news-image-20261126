# The World in One Day — Thursday 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/Sidik9991/makefun-news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/Sidik9991/makefun-news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126)

An entry in the make.fun bounty
[news-image-20261126](https://make.fun/bounty/news-image-20261126) —
"Sum up 26 November's world news in one image".

`entry.png` is a one-page news atlas of **Thursday 26 November 2026**:
37 dated stories across 8 regions, 15 of them pictured — three large
leads (Russia hits two grain ships near Odesa; Congo's Ebola outbreak
passes 12,000 cases; Asia's markets bounce as Wall Street sits out
Thanksgiving), twelve smaller pictured panels, a numbered pin map, a
six-number KPI strip and a 22-line digest. A DATE CHECK strip on the
page names the big stories set aside as other days' news (the Cairo
tanker fire of Wed evening, Wednesday's tariff unveiling, the 18–23 Nov
heat streak), and every lead was verified for its date against two
independent outlets before it was drawn.

## How it runs

- `main.ts` (Node 22, standard library only) validates the committed
  `entry.png` against the competition's file rules — real PNG bytes,
  at most 1 MiB, at most 1024×1024, IEND-terminated — and copies it
  byte-for-byte to the output directory as `entry.png`. Two runs write
  identical bytes.
- `draw.py` is the generator that drew the page (PIL, in this repo for
  the record; the graded program is `main.ts`). It refuses to truncate
  text silently: any overflow is printed as a warning, and the shipped
  render has none.
- `SOURCES.md` carries the per-story sourcing and date evidence for
  everything on the page, including what was discarded and why.
