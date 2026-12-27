# Alex and the Primordial God

This folder contains a locally rendered, 5-minute Russian-language animatic
for the supplied 20-scene script. The character rigs now have timed mouth
movement, blinking, emotion changes, idle motion, and scene-specific gestures;
Alex walks into the temple, Loki enters from shadow, and Anubis emerges in the
Egypt scene.

- `alex-primordial-god-60fps.mp4` is the H.264 landscape export (1920x1080,
  60 fps) with a synthesized Russian voice track.
- `render.py` is the source for the local render. Character designs and scene
  backgrounds are drawn as layered 2D shapes by the renderer.

The renderer requires Python 3, Pillow, FFmpeg with `libx264`, and `espeak-ng`.
From the repository root, run:

```sh
python3 output/alex-primordial-god/render.py
```

The scene art uses layered procedural linework, atmospheric effects, and
character-specific costume and expression details. It remains a 2D animatic,
not a frame-by-frame anime production; facial motion is approximate rather than
phoneme-synchronized.
