# AGENTS.md — Ableton Sound Design Agent

## Overview
`ableton-sound-agent` is a Python MCP server, Ableton Live 12 Remote Script (`SoundDesignAgentOSC`), hybrid audio/preset indexer, and Antigravity/Claude Agent Skill (`skills/sound-designer`) that lets an AI assistant index samples/VSTs/presets, analyze reference audio & melodies, and build/audition sounds directly inside Ableton Live 12 Suite.

## Commands & Checks
Always use `uv` (pinned to Python 3.11 in `.python-version`, matching Ableton Live 12's embedded Python 3.11 runtime):

- **Install core + dev dependencies**: `uv sync --extra dev`
- **Install local ML audio extras (`LAION-CLAP` + `basic-pitch`) on the music laptop**: `uv sync --extra ml --extra dev`
- **Run automated test suite**: `uv run pytest -v`
- **Install Ableton Live 12 Remote Script symlink**: `uv run sound-agent-install-script`
- **Install `sound-designer` Agent Skill**: `uv run sound-agent-install-skill`
- **Ping Ableton Live 12 over OSC**: `uv run sound-agent-cli ping-live`
- **Index sample/preset libraries**: `uv run sound-agent-cli index`
- **Run MCP server (stdio)**: `uv run sound-agent-mcp`

## Critical Safety & Authorization Boundaries
1. **Strictly Read-Only Host Databases**:
   - Never open `~/Library/Application Support/Ableton/Live Database/*.db` or `~/Library/Application Support/Native Instruments/Komplete Kontrol/komplete.db3` in read-write mode.
   - Always copy the target `.db` / `.db3` file to a temporary directory first and connect using SQLite `mode=ro&immutable=1`.
2. **Mount-Safe External Drive Indexing**:
   - Native Instruments content lives on an external drive (`/Samples/NI_Libraries` or `/Volumes/Samples/NI_Libraries`).
   - If a configured scan root directory is unmounted or missing at the mount root, mark previously indexed records for that root as `volume_mounted = 0` rather than deleting cached metadata or embeddings.
3. **Ableton Remote Script Compatibility**:
   - `ableton_remote_script/SoundDesignAgentOSC/` runs inside Ableton Live 12's embedded Python 3.11 interpreter without external `pip` packages! Only Python 3.11 standard library modules and Ableton's built-in `_Framework` / `Live` modules may be imported inside `ableton_remote_script/`.
   - Include a zero-dependency pure-Python minimal OSC 1.0 encoder/decoder inside `ableton_remote_script/SoundDesignAgentOSC/osc_codec.py` so Live requires zero external package hacks.
