# Ableton Live 12 Sound Design Agent — Master Implementation Plan

> [!TIP]
> **Resuming on the Music Production Laptop**:
> Open this cloned repository as your active workspace in Antigravity and prompt:
> *"Read `AGENTS.md` and `PLAN.md`, verify my local Ableton Live 12 / VST3 / Komplete paths, and begin implementing Phase 1 (`SoundDesignAgentOSC` Remote Script) through Phase 5."*

---

## Goal Description

Build a conversational, autonomous **Sound Design Agent** for **Ableton Live 12 Suite** on macOS, delivered as a local **Python MCP Server + Antigravity/Claude Agent Skill** paired with a custom **Ableton Python Remote Script**.

The system enables you to:
1. **Index your entire sonic inventory** — audio samples, Ableton Live 12 racks/presets (`.adg`/`.adv`), Native Instruments Komplete / NKS libraries (`komplete.db3` + `.nksf`), Vital patches (`.vital` JSON), and third-party VST3 plugins/presets (Serum, Serum 2, Phase Plant, Pigments, Diva, Arturia, Kontakt) using local DSP extraction + Apple Silicon-accelerated `LAION-CLAP` semantic audio embeddings.
2. **Analyze tones, clips, and melodies** — drop any audio clip, stem, or voice memo into chat to extract its MIDI melody/chords (`basic-pitch`), quantitative spectral/envelope profile (`librosa`), and a structured synthesis recipe via **Gemini multimodal audio analysis**.
3. **Recommend or build sounds directly in Ableton Live 12** — create tracks, program MIDI clips, dial in 100% native parameters on Live 12 Suite devices (`Drift`, `Meld`, `Wavetable`, `Operator`, `Simpler`, `Roar`, `Saturator`, `EQ Eight`, `Hybrid Reverb`), generate complete `Vital` patches from scratch, load pre-mapped VST3/NKS templates, and refine patches through a closed **Render -> Listen -> Refine** audio feedback loop.

---

## System Architecture

```mermaid
flowchart TB
    subgraph Client["Host AI Client (Antigravity / Claude / Cursor)"]
        Chat["Conversational Prompt + Reference Audio Clip"]
        Skill["sound-designer Skill (Synthesis Recipes + Live 12 Device Maps)"]
    end

    subgraph MCP["Sound Design MCP Server (Python / uv)"]
        Router["FastMCP Tool Layer"]
        Search["Hybrid Search Engine (Semantic + DSP + Tag Filters)"]
        Ears["Reference Listener & Audition Loop (Gemini API + basic-pitch + STFT Diff)"]
        Builders["Patch Builders (Live 12 Stock, Vital JSON, VST3 .adv Templates)"]
    end

    subgraph Storage["Local Catalog (~/.sound-design-agent)"]
        SQLite["SQLite Metadata DB (Samples, Live 12 DB, NI komplete.db3, Presets)"]
        Lance["LanceDB Vector Store (512-d CLAP Audio Embeddings)"]
    end

    subgraph AudioHost["Local Audio & DAW Execution (macOS)"]
        Pedalboard["Spotify Pedalboard (Headless VST3 Inspection & Offline Preview Render)"]
        OSC["SoundDesignAgentOSC Remote Script (UDP 11000 / 11001)"]
        Ableton["Ableton Live 12 Suite (Tracks, Clips, Stock Synths, Racks, VST3s)"]
    end

    Chat --> Skill
    Skill --> Router
    Router --> Search
    Router --> Ears
    Router --> Builders
    Search <--> SQLite
    Search <--> Lance
    Builders --> Pedalboard
    Builders <--> OSC
    OSC <--> Ableton
    Ears <--> Pedalboard
    Ears <--> OSC
```

### Closed-Loop "Render -> Listen -> Refine" Workflow

```mermaid
sequenceDiagram
    participant U as User
    participant A as Agent + MCP Server
    participant G as Gemini Multimodal API
    participant L as Ableton Live 12 / Pedalboard

    U->>A: "Recreate the warm detuned pluck from ref_loop.wav and play its melody"
    A->>A: Extract MIDI notes (basic-pitch) + DSP envelope/spectrum (librosa)
    A->>G: Send ref_loop.wav + DSP profile for synthesis deconstruction
    G-->>A: Recipe: Drift (2x Saw/Tri, +7c detune, LP24 @ 1.4kHz, snappy decay, Chorus + Roar)
    A->>L: Create MIDI track, write extracted MIDI clip, load Drift + FX chain, set initial params
    loop Up to 3 Audition Iterations
        A->>L: Render/resample 3s audio bounce of candidate patch
        A->>G: Compare [ref_loop.wav, candidate_render.wav] + STFT spectral delta
        G-->>A: Critique: "Too bright above 4kHz, attack 15ms too slow, needs more chorus width"
        A->>L: Adjust Drift LP cutoff (-280Hz), Env1 Attack (2ms), Chorus Amount (+18%)
    end
    A-->>U: Sound built on Track 4 + summary of signal chain & Macro mappings
```

---

## Key Architectural & Safety Decisions

### Three-Tier Third-Party VST Strategy
By default, Ableton's LOM hides internal proprietary VST browsers and only exposes third-party VST knobs enabled via Live's **Configure** button (up to 128 parameters).
1. **Tier 1 — Zero-Friction Full Control (`Live 12 Stock` + `Vital` + `NI Komplete Kontrol`)**:
   - **Live 12 Suite devices** (`Drift`, `Meld`, `Wavetable`, `Operator`, `Roar`, etc.) expose 100% of parameters natively over OSC.
   - **Vital** `.vital` presets are plain JSON—the agent generates complete patches (oscillators, LFO shapes, mod matrix, FX) directly as files and loads them.
   - **Komplete Kontrol VST3** automatically exposes its 8 NKS macro knobs per page to Ableton's LOM for Kontakt, Diva, Arturia V Collection, and Komplete instruments without manual configuration, and its `komplete.db3` SQLite catalog gives instant access to all NKS preset metadata.
2. **Tier 2 — Pre-Configured `.adv` Agent Templates (`Serum`, `Serum 2`, `Phase Plant`, `Pigments`, `Diva`)**:
   - A one-time setup workflow saves an Ableton `.adv` wrapper in `~/Music/Ableton/User Library/Presets/Instruments/SoundDesignAgent/` for each flagship VST with its core 32–64 synthesis parameters pre-configured. Whenever the agent loads `Serum_Agent.adv` via Live's Browser API, all mapped parameters are immediately controllable via OSC.
3. **Tier 3 — Headless VST3 Auditioning & `.vstpreset` Indexing (`pedalboard`)**:
   - Outside Live, Spotify's `pedalboard` loads `.vst3` bundles headlessly in Python to inspect *all* parameters, load `.vstpreset` files, and render 3-second preview WAVs so presets are indexed by actual sound.

### Confirmed User Paths & Runtime Settings
- **Ableton User Library**: `~/Music/Ableton/User Library`
- **Splice Sample Library**: `~/Splice/sounds`
- **Native Instruments External Drive**: `/Samples/NI_Libraries` (auto-detecting `/Volumes/Samples/NI_Libraries` on macOS, with **mount-safe indexing** so unmounting the external drive marks entries `volume_mounted=False` rather than deleting cached metadata/embeddings)
- **Read-Only Host Databases**: Always copy `~/Library/Application Support/Ableton/Live Database/Live-files-*.db` and `~/Library/Application Support/Native Instruments/Komplete Kontrol/komplete.db3` to a temp snapshot and open with `mode=ro&immutable=1`.
- **Audition Capture**: **Zero-Driver Track Bounce** via a temporary Post-FX resampling audio track inside saved `.als` projects, reading `clip.file_path` directly from `Samples/Recorded/`.
- **Gemini Authentication**: `GEMINI_API_KEY` via `.env` + `google-genai` SDK.

---

## Component Breakdown & Target Files

### Component 1: Ableton Live 12 Remote Script Bridge (`ableton_remote_script/SoundDesignAgentOSC/`)
Runs inside Ableton Live 12's embedded Python 3.11 interpreter (stdlib + Live LOM only; symlinked into `~/Music/Ableton/User Library/Remote Scripts/SoundDesignAgentOSC/`):
- `__init__.py` & `manager.py`: ControlSurface registration and main-thread scheduled UDP OSC server (`127.0.0.1:11000` in / `11001` out) with pure-stdlib OSC 1.0 codec (`osc_codec.py`).
- `handlers/browser_handler.py`: Traverses `Application.Browser` (`instruments`, `audio_effects`, `midi_effects`, `plugins`, `user_library`, `packs`, `samples`) and executes `browser.load_item(item)`.
- `handlers/device_handler.py`: `/agent/device/get_schema`, `/agent/device/set_params_batch`, and `PluginDevice.presets` / `selected_preset_index`.
- `handlers/clip_and_resample.py`: Polyphonic MIDI clip writer + Zero-Driver Post-FX Track Bounce returning `clip.file_path`.
- `src/sound_agent/ableton/osc_client.py`: Async UDP client with request/response correlation and Pydantic schemas.

### Component 2: Hybrid Catalog & Audio Indexer (`src/sound_agent/indexer/`)
- `schema.py`: SQLite tables (`samples`, `presets`, `plugins`, `ableton_racks`, `scan_state`) + LanceDB `audio_embeddings` table (`vector[512]`, `item_type`, `category`, `key_signature`, `bpm`, `brightness`, `attack_ms`, `volume_mounted`).
- `sample_indexer.py`: Mount-aware incremental `xxhash` scanner + `librosa` DSP telemetry + Apple Silicon MPS `laion/clap-htsat-unfused` embeddings.
- `db_harvesters.py`: Read-only snapshot harvesters for Live 12 SQLite DB and NI `komplete.db3`.
- `preset_indexer.py`: `.adv`/`.adg` gzipped XML parser, `.vital` JSON parser, and headless `pedalboard` VST3 3-second preview renderer.

### Component 3: Multimodal "Ears" & Reference Deconstruction (`src/sound_agent/ears/`)
- `reference_analyzer.py`: `basic-pitch` MIDI note/bend extraction + `librosa` ADSR/harmonic/stereo telemetry + Gemini multimodal `SoundDesignBlueprint` synthesis recipe generator.
- `audition_loop.py`: Multi-Resolution STFT distance + `[reference_audio, candidate_render]` Gemini multimodal critique loop returning structured parameter deltas.

### Component 4: Patch & Rack Builders (`src/sound_agent/builders/`)
- `ableton_devices.py`: Parameter adapters and unit normalizers for `Drift`, `Meld`, `Wavetable`, `Operator`, `Analog`, `Simpler`, `Roar`, `Saturator`, `EQ Eight`, `Auto Filter`, `Chorus-Ensemble`, `Hybrid Reverb`, `Echo`, and `Glue Compressor`.
- `vital_generator.py`: Declarative `VitalPatchSpec` -> `.vital` JSON patch synthesizer validated via headless `Vital.vst3` in `pedalboard`.
- `vst_templates.py`: `capture_vst_template` helper for Serum, Serum 2, Phase Plant, Pigments, and Diva `.adv` templates.

### Component 5: MCP Server & Sound Designer Skill
- `src/sound_agent/mcp_server.py`: FastMCP server exposing `search_sonic_library`, `find_similar_audio`, `analyze_reference_clip`, `get_live_session_state`, `create_sound_on_track`, `generate_vital_preset`, `modify_track_devices`, `audition_and_refine_track`, and `index_library`.
- `skills/sound-designer/SKILL.md` + `references/` (`synthesis_recipes.md`, `live12_suite_devices.md`, `frequency_and_gain_staging.md`).

---

## Implementation Phases (Execute on Music Laptop)

- [ ] **Phase 1 — Ableton Live 12 Bridge & Stock Device Control**: Implement `SoundDesignAgentOSC`, symlink into Live 12, verify `ping-live`, Browser loading, `Drift`/`Wavetable`/`Operator`/`Roar` parameter control, MIDI clip writing, and Zero-Driver Track Bounce.
- [ ] **Phase 2 — Hybrid Library Indexer**: Inspect local Live 12 DB & `komplete.db3` schemas read-only; implement SQLite + LanceDB store, mount-safe sample indexer (`Splice`, `User Library`, `/Samples/NI_Libraries`), and `.adv`/`.vital` parsers.
- [ ] **Phase 3 — Multimodal Ears & Closed-Loop Audition**: Implement `basic-pitch` MIDI transcription, `librosa` telemetry, Gemini multimodal deconstruction, and `audition_and_refine_track`.
- [ ] **Phase 4 — Vital Patch Synthesizer & VST3 Integration**: Probe local `Vital.vst3` / `Serum` / `Diva` via `pedalboard`; build `.vital` JSON generator and `.adv` template capture workflow.
- [ ] **Phase 5 — Full MCP Wiring & End-to-End Verification**: Register `ableton-sound-designer` MCP server and install `sound-designer` skill; verify end-to-end reference clip -> melody + synth patch + closed-loop refinement in Ableton Live 12.
