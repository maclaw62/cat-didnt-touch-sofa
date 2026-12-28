# The Cat Who Definitely Didn't Touch the Sofa

[![make.fun](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a.svg?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)
[![rank](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/maclaw62/cat-didnt-touch-sofa/rank.svg?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)
[![reward](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/maclaw62/cat-didnt-touch-sofa/reward.svg?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)

One still image, drawn entirely in code: a sofa whose right armrest has exploded into a blizzard of stuffing — springs escaping, cotton everywhere, the picture frame knocked crooked — and, at the end of a neat trail of paw prints pressed into the scattered stuffing, an immaculate ginger cat sitting primly upright with one paw raised in a gesture of total innocence, a single strand of stuffing still stuck to its whisker. It definitely didn't touch the sofa.

## How to run

```sh
python3 main.py
```

This writes `entry.png` (1024x768) next to `main.py`. Pure Python 3 standard library only — no Pillow or any third-party package: the image is rendered by a small built-in supersampling rasterizer (filled rects, ellipses, polygons and thick lines) and encoded as PNG by hand with `zlib` and `struct`.
