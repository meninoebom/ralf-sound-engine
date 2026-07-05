# Sample Tracks

Sample tracks are declared in the performance config and created dynamically at load time. Audio files live in `samples/`.

**Config format** (in `.perf.json` → `sample_tracks` array):

```json
{
  "name": "Foundation 1",
  "file": "foundation-01.wav",
  "color": "#f90",
  "category": "foundation",
  "volume": -6,
  "sends": { "reverb": -14, "delay": -18 },
  "mode": "loop",
  "interval": "1m",
  "muted_in_scenes": [0, 1]
}
```

| Field | Required | Description |
|-------|----------|-------------|
| `name` | yes | Display name in UI |
| `file` | yes | Filename in `samples/` directory |
| `color` | no | UI color (default: #aaa) |
| `category` | no | Musical primitive category (foundation, groove, bass, etc.) |
| `volume` | no | Channel volume in dB (default: -6) |
| `sends` | no | `{ "reverb": dB, "delay": dB }` send levels |
| `mode` | yes | `"loop"` (transport-synced repeat) or `"oneshot"` (action-triggered) |
| `interval` | loop only | Tone.js time value for loop interval (e.g., `"2m"`, `"1m"`, `"4n"`) |
| `muted_in_scenes` | no | Array of scene indices where this track is muted |

**Track indexing:** Synth tracks occupy indices 0-5, sample tracks start at 6+. All existing actions (mute, unmute, emphasis, reverb throw, etc.) work on sample tracks by index.

**Test samples:** Generate with `node tools/generate-test-samples.js`. Creates synthetic WAV files in `samples/`.
