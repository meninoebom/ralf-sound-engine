#!/usr/bin/env python3
"""Enrich a minimal Blender .perf.json with the sound-engine reactive scaffold.

The standalone Blender (github.com/meninoebom/ralf-blender) generates a
runtime-agnostic config: sample_tracks, scenes, category_indices,
starting_scene. This script layers the four-system reactive engine wiring
(gestures, streams, stacks, intents, signals) on top, building trigger
pools from the config's category_indices.

Usage:
    python3 tools/enrich-perf-config.py song.perf.json [-o enriched.perf.json]

Without -o, enriches in place.
"""

import argparse
import json
from pathlib import Path


def _trigger_pool(indices, weight=1):
    return [
        {"action": "trigger_sample", "args": {"track": i}, "weight": weight}
        for i in indices
    ]


def enrich(config: dict) -> dict:
    category_indices = config.get("category_indices", {})
    hook_indices = category_indices.get("hook", [])
    accent_indices = category_indices.get("accent", [])

    config.setdefault("swing", 0)
    config.setdefault("swing_subdivision", "16n")
    config.setdefault("tracks", [])

    config["gestures"] = {
        "/gesture/1": {
            "name": "pull back",
            "streams": {"energy_down": 1, "all_movement": 1},
            "stacks": {"total_moves": 1, "pull_back_streak": 1},
            "intents": ["strip_energy"],
            "signals": ["stop"],
        },
        "/gesture/2": {
            "name": "push energy",
            "streams": {"energy_up": 1, "all_movement": 1},
            "stacks": {"total_moves": 1, "push_streak": 1},
            "intents": ["add_energy"],
            "signals": ["start"],
        },
        "/gesture/3": {
            "name": "structure shift",
            "streams": {"structure_rate": 1, "all_movement": 1},
            "stacks": {"total_moves": 1, "structure_count": 1},
            "intents": ["shift_structure"],
            "signals": [],
        },
    }

    config["streams"] = {
        "energy_down": {
            "window_ms": 5000,
            "thresholds": [{"above": 6, "action": {"intent": "frantic_strip"}}],
        },
        "energy_up": {
            "window_ms": 5000,
            "thresholds": [{"above": 6, "action": {"intent": "explosive_build"}}],
        },
        "structure_rate": {
            "window_ms": 5000,
            "thresholds": [{"above": 4, "action": {"intent": "total_reset"}}],
        },
        "all_movement": {
            "window_ms": 5000,
            "thresholds": [{"above": 10, "action": {"intent": "peak_frenzy"}}],
        },
    }

    config["stacks"] = {
        "total_moves": {
            "triggers": [
                {"at": 5, "action": {"intent": "minor_shift"}, "reset": False},
                {"at": 15, "action": {"intent": "breakthrough"}, "reset": True},
            ],
        },
        "pull_back_streak": {
            "triggers": [{"at": 5, "action": {"intent": "full_breakdown"}, "reset": True}],
        },
        "push_streak": {
            "triggers": [{"at": 5, "action": {"intent": "scene_advance"}, "reset": True}],
        },
        "structure_count": {
            "triggers": [{"at": 3, "action": {"intent": "structure_payoff"}, "reset": True}],
        },
    }

    config["intents"] = {
        "strip_energy": [
            {"action": "scene_down", "weight": 3},
            {"action": "filter_sweep", "args": {"freq": 300, "duration": 3000}, "weight": 2},
            {"action": "hush_master", "args": {"drop": 0.4, "duration": 2500}, "weight": 1},
        ],
        "add_energy": [
            {"action": "scene_up", "weight": 3},
            {"action": "trigger_hook", "weight": 2},
        ] + _trigger_pool(accent_indices, 2),
        "shift_structure": [
            {"action": "swap_variant", "weight": 3},
            {"action": "breakdown", "args": {"duration": 6000}, "weight": 2},
            {"action": "trigger_hook", "weight": 1},
        ],
        "frantic_strip": [
            {"action": "scene_down", "weight": 2},
            {"action": "breakdown", "args": {"duration": 8000}, "weight": 2},
            {"action": "hush_master", "args": {"drop": 0.6, "duration": 4000}, "weight": 1},
        ],
        "explosive_build": [
            {"action": "scene_up", "weight": 2},
            {"action": "trigger_hook", "weight": 2},
            {"action": "bass_drop", "weight": 1},
        ],
        "total_reset": [
            {"action": "fire_scene", "args": {"scene": 0}, "weight": 2},
            {"action": "bass_drop", "weight": 1},
        ],
        "peak_frenzy": [
            {"action": "fire_scene", "args": {"scene": 4}, "weight": 2},
        ] + _trigger_pool(hook_indices, 1) + _trigger_pool(accent_indices, 1),
        "minor_shift": [
            {"action": "trigger_accent", "weight": 2},
            {"action": "swap_variant", "weight": 1},
        ],
        "breakthrough": [
            {"action": "scene_up", "weight": 3},
            {"action": "trigger_hook", "weight": 2},
            {"action": "bass_drop", "weight": 1},
        ],
        "full_breakdown": [
            {"action": "fire_scene", "args": {"scene": 0}, "weight": 2},
            {"action": "breakdown", "args": {"duration": 10000}, "weight": 2},
        ],
        "scene_advance": [
            {"action": "scene_up", "weight": 3},
            {"action": "trigger_accent", "weight": 1},
        ],
        "structure_payoff": [
            {"action": "swap_variant", "weight": 2},
            {"action": "scene_up", "weight": 2},
            {"action": "trigger_hook", "weight": 1},
        ],
    }

    config["signals"] = {
        "start": {
            "action": "start_playing",
            "condition": {"state_equals": "stopped"},
        },
        "stop": {
            "action": "stop_playing",
            "condition": {"state_equals": "playing", "min_elapsed_ms": 300000},
        },
    }

    # Scenes need explicit mutes for the engine (pure sample configs have none)
    for scene in config.get("scenes", []):
        scene.setdefault("mutes", [])

    # Filter out empty intent pools
    config["intents"] = {k: v for k, v in config["intents"].items() if v}

    return config


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path, help="minimal .perf.json from the Blender")
    parser.add_argument("-o", "--output", type=Path, default=None,
                        help="output path (default: enrich in place)")
    args = parser.parse_args()

    config = json.loads(args.config.read_text())
    enriched = enrich(config)
    output_path = args.output or args.config
    output_path.write_text(json.dumps(enriched, indent=2) + "\n")
    print(f"Enriched config written to {output_path}")


if __name__ == "__main__":
    main()
