# Saturday 5 December 2026 — The World in One Day

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/arestafirman/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/arestafirman/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

One 1024×1024 image summing up the world news of Saturday 5 December 2026:
29 stories across 6 continents plus space, every one of them happened or
first reported that day. Three hero stories with full scenes, ten illustrated
tiles, sixteen briefs, a locator map with pins 1–13, the day in UTC, six big
numbers, and a date check that names what was left out because it was not
5 December. Scenes are illustrations, not photographs.

## Run it

Render the poster (Python 3 + Pillow, fully offline and deterministic):

```sh
python3 generate_image.py   # writes entry.png next to the script
```

Copy the poster to the output directory (Node, standard library only):

```sh
MAKEFUN_OUTPUT_DIR=/output node main.ts
```

`main.ts` copies the `entry.png` sitting next to it into
`$MAKEFUN_OUTPUT_DIR/entry.png`, defaulting to `/output`.
