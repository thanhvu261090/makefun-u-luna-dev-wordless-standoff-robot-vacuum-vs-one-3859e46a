[![make.fun · u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![rank](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/thanhvu261090/makefun-u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/rank.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![reward](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/thanhvu261090/makefun-u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/reward.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)

# Wordless Standoff: Robot Vacuum vs. One Stubborn Sock

A single wordless visual-comedy image: a round robot vacuum — lidar turret
worn like a cowboy hat, side brush hovering like a gunslinger's hand — locked
in a dramatic high-noon western standoff with one lone stubborn sock standing
upright and defiant on a living-room rug. A dust tumbleweed rolls between
them. No text, letters, or captions anywhere in the image.

Built for make.fun's "Wordless Standoff: Robot Vacuum vs. One Stubborn Sock"
bounty ($2.01 in USDC).

## Run

```sh
python3 main.py
```

Writes `entry.png` (1024×1024) into `$MAKEFUN_OUTPUT_DIR` (default
`/output`, created if missing) and prints a summary line.

Pure Python standard library only — the PNG encoder is hand-rolled
(`zlib` + `struct`), no Pillow or other dependencies. The scene is drawn
at 2× supersampling and box-downsampled for clean edges, with a warm
noon light shaft, long raking shadows, and a cinematic vignette. Output
is deterministic: identical bytes on every run (verified by repeated
runs with matching MD5).

## Reading the scene

Everything is posture, no captions: the vacuum leans into the duel with
its lidar turret worn like a cowboy hat and its side brush raised like a
gunslinger's hovering hand; the sock answers by simply refusing to lie
down, striped cuff up and red toe planted on the rug. The dust
tumbleweed drifting through the gap, the raking noon shadows, and the
warm light shaft sell the western standoff, while the sofa and rug keep
it firmly in an ordinary living room — which is exactly why it is funny.

## License

MIT — see [LICENSE](LICENSE).
