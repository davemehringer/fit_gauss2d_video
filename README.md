# Astroviper Multi-Gaussian 2D Fitting Explainer

This project contains source files for producing technical video explainers about
multi-Gaussian 2D fitting in astronomical image planes.

There are two related render paths:

- `script.py` defines a Manim scene sequence explaining the fitting workflow.
- `generate_gaussian_fit_video.py` generates a standalone matplotlib animation of
  a noisy two-Gaussian least-squares fit.

Rendered videos, voiceover audio, Manim caches, and temporary media are generated
products and should not be committed to git.

## Source Files

The base reproducible repo should include:

```text
README.md
LICENSE
.gitignore
plan.md
script.py
generate_gaussian_fit_video.py
render.sh
render_production.sh
mux_voiceover.sh
concat.txt
concat_1080p60.txt
voiceover_draft.txt
voiceover_gaussian_fit.txt
```

## Generated Files

Do not commit generated products such as:

```text
media/
__pycache__/
*.pyc
*~
*.mp4
*.mp3
*.ogg
*.png
.claude/
```

The `media/` directory is produced by Manim. Root-level video and audio files are
rendered or muxed outputs. The text voiceover scripts are source material; the
audio files created from them are products.

## Dependencies

Runtime dependencies inferred from the scripts:

- Python 3.11 or newer
- Manim
- NumPy
- Matplotlib
- SciPy
- imageio
- FFmpeg
- Optional: `edge-tts` or another text-to-speech tool for regenerating voiceover
  audio from the narration text files

One way to install the Python dependencies:

```bash
python -m pip install manim numpy matplotlib scipy imageio edge-tts
```

FFmpeg must also be available on `PATH`.

## Rendering The Manim Explainer

Draft render:

```bash
bash render.sh
```

Production render:

```bash
bash render_production.sh
```

These scripts render the Manim scenes and then stitch the scene clips with
FFmpeg using `concat.txt` or `concat_1080p60.txt`.

## Rendering The Gaussian Fit Animation

Run:

```bash
python generate_gaussian_fit_video.py
```

This writes:

```text
gaussian_fit_algorithm.mp4
gaussian_fit_algorithm_snr30_harder_fit_poster.png
```

Both are generated products.

## Adding Voiceover

The mux helper combines an existing video with an existing audio file:

```bash
bash mux_voiceover.sh voiceover_draft.ogg final.mp4 final_voiced.mp4
```

For the standalone Gaussian fit animation:

```bash
ffmpeg -y \
  -i gaussian_fit_algorithm.mp4 \
  -i voiceover_gaussian_fit.mp3 \
  -c:v copy \
  -c:a aac \
  -shortest \
  gaussian_fit_algorithm_voiced.mp4
```

Voiceover text lives in:

```text
voiceover_draft.txt
voiceover_gaussian_fit.txt
```

If using `edge-tts`, regenerate audio with commands like:

```bash
python -m edge_tts \
  --voice en-US-JennyNeural \
  --file voiceover_gaussian_fit.txt \
  --write-media voiceover_gaussian_fit.mp3
```

## Current Notes

`concat.txt` and `concat_1080p60.txt` reference
`Scene10_LimitationsAndRoadmap.mp4`, but `Scene10_LimitationsAndRoadmap` is
currently commented out in `script.py`, and the render scripts only render
Scenes 1 through 9. To make the Manim render path fully consistent, either:

- restore `Scene10_LimitationsAndRoadmap` and add it to both render scripts, or
- remove the Scene10 entry from both concat files.

Until that is fixed, the concat step can fail if the Scene10 clip is absent.
