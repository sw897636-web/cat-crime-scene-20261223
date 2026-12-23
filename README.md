# Cat Crime Scene: Wordless Comedy

[![make.fun](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae.svg)](https://make.fun/c/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)
[![rank](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/sw897636-web/cat-crime-scene-20261223/rank.svg)](https://make.fun/c/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)
[![reward](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/sw897636-web/cat-crime-scene-20261223/reward.svg)](https://make.fun/c/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)

A wordless comic illustration for the make.fun bounty
"Cat Crime Scene: Wordless Comedy": an orange tabby sits proudly outside a
dashed chalk circle, one paw raised in surrender, while the overturned
terracotta flowerpot, spilled soil, drooping plant, escaped shard and muddy
pawprint trail tell the real story. No captions, no lettering, no speech
bubbles.

`main.py` is a pure-standard-library renderer (no Pillow, no numpy): it draws
the scene with scanline primitives at 2x supersampling, box-downsamples to
1024x1024, and hand-writes the PNG via `zlib` + `struct` to
`$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`).

Run it:

```bash
python3 main.py
```

MIT licensed; see `LICENSE`.
