# Action Vocabulary

Actions are the contract between performance config and runtime. Current vocabulary:

| Action | Args | Description |
|--------|------|-------------|
| `start_playing` | — | Begin transport |
| `stop_playing` | — | Stop transport |
| `fire_scene` | `scene` | Jump to scene by index |
| `fire_next_scene` | — | Advance to next scene |
| `mute_track` | `track` | Mute a track |
| `unmute_track` | `track` | Unmute a track |
| `timed_unmute` | `track`, `duration` | Unmute temporarily |
| `emphasis_track` | `track`, `boost`, `duration` | Temporary volume boost |
| `hush_master` | `drop`, `duration` | Temporary master volume dip |
| `filter_sweep` | `freq`, `duration` | Sweep master filter to target Hz |
| `breakdown` | `duration` | Kill kick+perc, drench in reverb, sweep down |
| `reverb_throw` | `track`, `duration` | Momentarily drench track in reverb |
| `bass_drop` | — | Silence → kick+bass slam back |
| `tempo_shift` | `bpm`, `duration` | Temporary BPM change |
| `trigger_sample` | `track` | Play a one-shot sample track |
| `scene_up` | — | Advance one density layer toward Peak |
| `scene_down` | — | Retreat one density layer toward Bare |
| `trigger_hook` | — | Play random hook category sample |
| `trigger_accent` | — | Play random accent category sample |
| `swap_variant` | — | Cycle bass or harmonic_bed variant |

New runtimes (Max4Live, etc.) implement this same vocabulary using their native tools.
