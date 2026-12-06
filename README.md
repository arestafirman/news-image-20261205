# Saturday 5 December 2026 — 37 dated stories, 13 drawn scenes, every story sourced and date-checked

[![Make.fun competition](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/c/news-image-20261205)
[![Rank](https://make.fun/badge/news-image-20261205/arestafirman/news-image-20261205/rank.svg)](https://make.fun/c/news-image-20261205)
[![Reward](https://make.fun/badge/news-image-20261205/arestafirman/news-image-20261205/reward.svg)](https://make.fun/c/news-image-20261205)

A single 1024×1024 broadsheet poster covering Saturday 5 December 2026: three hero
stories with large drawn scenes, ten illustrated tiles, a world map with pins matching
stories 1–13, twenty-four one-line briefs, a "Saturday in numbers" strip, a UTC timeline
with exact clock times, and a date-check box listing stories deliberately left out or
flagged in place because they belong to another day. Every story happened or was first
reported on 5 December 2026 and carries its source plus a status chip
(CONFIRMED / OFFICIAL / REPORTED / CLAIM). All scenes are original illustrations drawn
with PIL shapes — no photographs, no network calls, fully offline and deterministic.

## Run it

```sh
python3 generate_image.py
MAKEFUN_OUTPUT_DIR=out node main.ts
```

The first command renders `entry.png` (1024×1024) beside the script; the second copies
it into the output directory named by `MAKEFUN_OUTPUT_DIR` (created if needed).
Requires Python 3 with Pillow and the DejaVu fonts, plus Node.js (standard library only).
