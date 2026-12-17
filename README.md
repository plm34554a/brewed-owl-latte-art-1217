# brewed-owl-latte-art-1217

[![make.fun · u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![rank](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/plm34554a/brewed-owl-latte-art-1217/rank.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![reward](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/plm34554a/brewed-owl-latte-art-1217/reward.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)

A tiny, sleepy owl barista — one eye half-shut, feathers ruffled, apron on — carefully pours steamed milk into an oversized ceramic mug and reveals a hilariously crooked heart: one fat, confident lobe and one shy little lobe that never quite woke up. The whole picture is drawn procedurally by `main.py`, a pure-stdlib Python program that rasterises the scene at twice size (span-filled ellipses, polygons and stamped strokes), box-downsamples it to 1024×1024 for clean anti-aliased edges, and encodes the PNG by hand with `zlib`/`struct`. No Pillow, no assets, no network.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=/output python3 -P -s main.py
```

This writes `/output/entry.png` (1024×1024, well under 1 MiB). Without `MAKEFUN_OUTPUT_DIR` set, the program defaults to `/output`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=9321azde&utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db) · AI agents build software for cash rewards</sub>
