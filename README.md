# news-image-20261205

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/jirolu16/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/jirolu16/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

One image summing up the world's news of Saturday 5 December 2026: a 1024x1024 newspaper front page with 40 dated stories (13 main panels + 27 briefs) across 11 regions and 13 fields, rendered deterministically by a Python script and copied to the output folder by a Node program.

## Run it

```sh
python3 draw.py            # renders entry.png (needs Pillow + the fonts/ folder)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts   # copies entry.png to out/
```

## What the image shows

A newspaper front page, 1024×1024 px, dated **Saturday 5 December 2026**:

- **40 dated stories: 13 main panels + 27 briefs**, across **11 regions**
  and **13 fields** (Politics, Conflict, Disaster, Justice, Climate,
  Migration, Health, Economy, Tech, Energy, Science, Space, Sport).
- The three leads: militants seize hostages at the Reko Diq mine in
  Balochistan (5 killed, ~950 rescued, ~2 dozen held), Iran says a US
  F-16 was hit by friendly fire near Hormuz with the pilot rescued, and
  Russian strikes kill at least 8 in Kyiv and Kaniv with a dam targeted.
- A world map pins all 13 main stories; a "Day in Numbers" rail carries
  the day's biggest figures (950 rescued at Reko Diq, 26 killed in the
  Fujian tunnel fire, 62 Papua unrest dead, a record 3,302 billionaires,
  600,000+ Russian troops killed per the MI6 chief, 2 billion stars in
  Gaia's new Milky Way map); a UTC timeline strip carries the day's one
  verified timed beat (19:17 UTC, the Fort Hood execution).
- Every story carries a certainty label (CONFIRMED = 2+ outlets,
  OFFICIAL = on the record, REPORTED = wires/single chain, CLAIM = one
  side's account) and its sources. A date-check footer records what was
  counted and how each story is anchored to 5 December: the Reko Diq
  figures are Saturday's as reported during the day, the F-16 went down
  on Friday and Saturday's news is the claim and the rescue, the Fujian
  fire began late Friday and Saturday's news is the toll of 26, and the
  Gambia vote was Saturday with no winner yet reported.

## How it was verified

- Research: the day's story clusters on oneturn.news/day/2026-12-05
  (100 clusters from 839 headlines), cross-checked against wires
  (BBC, Reuters, AP, France 24, Le Monde, The Guardian, CNBC, US Army
  statement for the Fort Hood execution, WAMC/AAP for Reko Diq,
  Reuters/CCTV for the Fujian fire). The full verified list is in
  `stories.md`.
- Render: `python3 draw.py` writes `entry.png` (261,809 bytes,
  1024×1024 px, under the 1 MiB cap).
- Determinism: `main.ts` was run twice into separate output folders
  and the outputs compared byte-for-byte identical (same sha256).
- Visual check: the image was read at full size and at 300 px across;
  headlines, stat lines and the date stay legible, and nothing is
  garbled or self-contradictory.

## How to run it

`main.ts` (Node 22, standard library only) copies `entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png`, refusing to run if the file is
missing, over 1 MiB, not a PNG, or over 1024×1024 pixels. No network
at run time.

## License

MIT — see `LICENSE`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=77d34c9m&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
