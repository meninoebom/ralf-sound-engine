# The Blender

Python CLI tool that turns any song into a performable remix. Takes a song, separates stems via Demucs, slices at bar boundaries, selects 12-18 curated samples across 7 musical primitive categories, and generates a complete `.perf.json`.

```bash
# Zero-config usage (needs .venv with deps)
.venv/bin/python -m blender ~/Music/my-song.wav

# Power user
.venv/bin/python -m blender song.wav --bpm 120 --stems drums,bass,vocals --verbose
```

**Input format:** WAV recommended. M4A/MP3 may work but WAV avoids codec issues with Demucs. Convert with `ffmpeg -i song.m4a song.wav`.

**Pipeline (v2):** Song → Demucs (stem separation) → Bar boundary detection (librosa beat tracking) → Bar-aligned slicing → 7-category primitive selection → .perf.json

## 7 Musical Primitive Categories

Instead of dumping hundreds of raw slices, the Blender selects the best representatives for each musical role:

| Category | What | Count | Mode | Source |
|----------|------|-------|------|--------|
| **foundation** | Rhythmic anchor (kick patterns) | 1-2 | loop | drums: highest energy bars |
| **groove** | Secondary rhythm (hats, shakers) | 1-2 | loop | drums: highest spectral centroid |
| **bass** | Distinct bass phrases | 2-3 | loop | bass: spectrally diverse selection |
| **harmonic_bed** | Chord/harmony backbone | 1-2 | loop | other: longest bars |
| **hook** | Most recognizable fragment | 1-2 | oneshot | vocals: highest energy |
| **texture** | Atmospheric, ambient | 1-2 | loop | all: lowest energy |
| **accent** | Short punchy moments | 3-5 | oneshot | all: highest energy/duration ratio |

**Total: 12-18 samples per song.** A dancer can mentally model this many things.

## 5 Density-Layer Scenes

Scenes control which categories are active. Start sparse, build UP:

| Scene | Name | Active Categories |
|-------|------|-------------------|
| 0 | Bare | texture |
| 1 | Skeletal | texture, harmonic_bed |
| 2 | Groove | foundation, groove, bass |
| 3 | Full | foundation, groove, bass, harmonic_bed |
| 4 | Peak | foundation, groove, bass, harmonic_bed, texture |

**Hook and accent are NEVER scene-controlled** — always gesture-triggered via `trigger_hook` and `trigger_accent` actions.

**Starting scene: 1 (Skeletal)**

## Blender-Specific Actions

| Action | Description |
|--------|-------------|
| `scene_up` | Advance one density layer toward Peak |
| `scene_down` | Retreat one density layer toward Bare |
| `trigger_hook` | Play random hook sample |
| `trigger_accent` | Play random accent sample |
| `swap_variant` | Cycle to next bass or harmonic_bed variant |

## File Structure

```
blender/
├── __init__.py          # Package
├── __main__.py          # CLI entry: python -m blender song.wav
├── pipeline.py          # Orchestrates all stages
├── separator.py         # Demucs stem separation
├── detector.py          # BPM + bar boundary detection (librosa)
├── slicer.py            # Bar-aligned slicing with energy/centroid analysis
├── categorizer.py       # 7-category musical primitive selection
├── config_generator.py  # v2 perf.json: density scenes, category intents
├── defaults.py          # Category limits, modes, colors, scene templates
└── requirements.txt     # Python dependencies
```

**Dependencies:** `pip install -r blender/requirements.txt` (demucs, librosa, soundfile, numpy). Use a venv: `.venv/bin/python`.

**Loading a blended song:** Select from the dropdown at http://localhost:8080 and click Load. The server lists all `.perf.json` files via `/perf-list`.

## Operational Learnings

- **WAV input required.** Demucs can fail silently on m4a. Always convert with ffmpeg first.
- **Bar-aligned > onset-based.** Onset detection on melodic content (piano, vocals) produces thousands of micro-slices. Bar-aligned slicing produces musically useful loops.
- **Teardown matters.** When switching configs, all Tone.js audio nodes (players, channels, sends, loops) must be disposed before loading new ones. The `teardownSamples()` function handles this.
- **Category indices in perf.json.** The `category_indices` field maps category names to track indices, enabling `trigger_hook`/`trigger_accent`/`swap_variant` to work without hardcoded indices.
