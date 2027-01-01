---
name: sound-designer
description: "Conversational and autonomous Sound Design Agent workflow for Ableton Live 12 Suite. Use when analyzing reference audio tones/melodies, searching indexed samples/presets/VSTs, designing synth patches (Live 12 Drift, Meld, Wavetable, Operator, Vital, Komplete/NKS, Serum), building FX racks, or running Render-Listen-Refine audition loops in Ableton Live."
---

# Ableton Live 12 Sound Designer Skill

## Core Operating Modes

1. **Conversational Co-Designer ("Explain & Recommend")**:
   - Deconstruct target sounds into **Oscillators / Sound Source -> Filter -> Envelopes & LFO Modulation -> Distortion / Character -> Spatial FX**.
   - Ground every recommendation in tools actually present in the user's indexed catalog (`search_sonic_library`).
2. **Autonomous Patch Builder ("Build & Audition in Live 12")**:
   - Inspect session tempo, key, and track layout (`get_live_session_state`).
   - Extract MIDI notes/chords when given an audio clip (`analyze_reference_clip`).
   - Prefer **Tier 1 native/open instruments** (`Drift`, `Meld`, `Wavetable`, `Operator`, `Simpler`, `Roar`, or generated `.vital` patches) when building complex patches from scratch, or **Komplete Kontrol / pre-configured `.adv` templates** when a specific analog/sampled character (`Diva`, `Kontakt`, `Serum`, `Phase Plant`, `Pigments`) fits best.
   - Always run up to 3 iterations of `audition_and_refine_track` (Render -> Listen -> Refine) before presenting the finished patch, keeping peak headroom around `-6 dBFS` and sub-bass mono below `120 Hz`.
