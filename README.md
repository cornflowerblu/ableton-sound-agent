# Ableton Live 12 Sound Design Agent

Conversational and autonomous Sound Design Agent for **Ableton Live 12 Suite** on macOS, built as a **FastMCP Server + Agent Skill + Zero-Dependency Ableton Remote Script**.

## Features
- **Mount-Safe Hybrid Library Indexer**: Indexes Splice samples (`~/Splice/sounds`), Ableton User Library (`~/Music/Ableton/User Library`), external Native Instruments libraries (`/Samples/NI_Libraries`), Ableton Live 12's SQLite database, NI Komplete Kontrol's `komplete.db3`, `.adv`/`.adg` racks, `.vital` patches, and `.vstpreset` files using `librosa` DSP telemetry + `LAION-CLAP` / `gemini-embedding-2` semantic vectors.
- **Reference Audio & Melody Deconstruction**: Extracts polyphonic MIDI notes (`basic-pitch` / `librosa.pyin`), ADSR & spectral profiles, and structured synthesis recipes using Gemini multimodal audio understanding.
- **Autonomous Live 12 Control**: Creates tracks, writes MIDI clips/melodies, loads stock Live 12 Suite devices (`Drift`, `Meld`, `Wavetable`, `Operator`, `Simpler`, `Roar`, `Saturator`, `EQ Eight`, `Hybrid Reverb`), generates complete `.vital` JSON patches from scratch, and loads pre-mapped VST3/NKS templates.
- **Closed-Loop Render -> Listen -> Refine**: Uses Ableton's native Post-FX track resampling (zero virtual audio drivers required) or headless Spotify `pedalboard` VST3 rendering to listen back to candidate patches, compute Multi-Resolution STFT spectral diffs, and iteratively refine parameters.

## Quick Start (Music Laptop)

```bash
cp .env.example .env
# Edit .env to add GEMINI_API_KEY

# Install core + ML audio dependencies (Apple Silicon)
uv sync --extra ml --extra dev

# Install Ableton Live 12 Control Surface & Agent Skill
uv run sound-agent-install-script
uv run sound-agent-install-skill

# Verify Ableton connection (after selecting SoundDesignAgentOSC in Live 12 Settings -> Link, Tempo & MIDI)
uv run sound-agent-cli ping-live

# Index databases, presets, and samples
uv run sound-agent-cli index
```

## MCP Client Configuration

Add to your Antigravity / Claude / Cursor MCP configuration:

```json
{
  "mcpServers": {
    "ableton-sound-designer": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "/ABSOLUTE/PATH/TO/ableton-sound-agent",
        "sound-agent-mcp"
      ]
    }
  }
}
```
