# Alex and the Primordial God

This folder contains a locally rendered, 5-minute Russian-language animatic
for the supplied 20-scene script.

- `alex-primordial-god-60fps.mp4` is the H.264 landscape export (1920x1080,
  60 fps) with a synthesized Russian voice track.
- `render.py` and `assets/olympus-*.jpg` are the source and stills used for the
  local render. Character/reference artwork is read from the repository's
  `skills/directing-stickman-videos/assets/b8` directory.

The renderer requires Python 3, Pillow, FFmpeg with `libx264`, and `espeak-ng`.
From the repository root, run:

```sh
python3 output/alex-primordial-god/render.py
```

The current renderer creates a simple 2D animatic with procedural characters,
scene art, captions, and local synthesized dialogue; it is not a frame-by-frame
anime production.
