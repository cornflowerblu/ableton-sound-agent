"""CLI entrypoints for setup, indexing, and Ableton Live diagnostics."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from sound_agent.config import load_config


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def install_remote_script() -> int:
    """Symlink SoundDesignAgentOSC into Ableton User Library/Remote Scripts."""
    cfg = load_config()
    src = _repo_root() / "ableton_remote_script" / "SoundDesignAgentOSC"
    if not src.exists():
        print(f"Remote script source not found: {src}", file=sys.stderr)
        return 1

    cfg.remote_scripts_dir.mkdir(parents=True, exist_ok=True)
    dest = cfg.remote_scripts_dir / "SoundDesignAgentOSC"
    if dest.is_symlink() or dest.exists():
        if dest.is_symlink() and dest.resolve() == src.resolve():
            print(f"Already linked: {dest} -> {src}")
            return 0
        print(f"Destination already exists at {dest}; remove or back it up first.", file=sys.stderr)
        return 1

    dest.symlink_to(src, target_is_directory=True)
    print(f"Linked {dest} -> {src}")
    print("Next: Enable 'SoundDesignAgentOSC' in Ableton Live 12 -> Settings -> Link, Tempo & MIDI.")
    return 0


def install_skill() -> int:
    """Copy or symlink the sound-designer skill into ~/.gemini/config/skills/."""
    src = _repo_root() / "skills" / "sound-designer"
    skills_root = Path("~/.gemini/config/skills").expanduser()
    skills_root.mkdir(parents=True, exist_ok=True)
    dest = skills_root / "sound-designer"
    if dest.is_symlink():
        dest.unlink()
    elif dest.exists():
        shutil.rmtree(dest)
    dest.symlink_to(src, target_is_directory=True)
    print(f"Installed skill symlink: {dest} -> {src}")
    return 0


def install_remote_script_entry() -> None:
    raise SystemExit(install_remote_script())


def install_skill_entry() -> None:
    raise SystemExit(install_skill())


def check_paths() -> int:
    """Inspect configured music-laptop paths and report mount/availability status."""
    cfg = load_config()
    checks = {
        "Ableton User Library": cfg.ableton_user_library,
        "Splice Sounds Root": cfg.splice_root,
        "NI External Libraries": cfg.ni_libraries_root,
        "Vital Presets Root": cfg.vital_root,
        "System VST3 Plug-Ins": cfg.vst3_root,
        "Ableton Live 12 DB Dir": cfg.ableton_db_dir,
        "NI Komplete DB (komplete.db3)": cfg.komplete_db_path,
    }
    print("Configured Sound Design Agent Paths:")
    for label, path in checks.items():
        status = "FOUND" if path.exists() else "MISSING / UNMOUNTED"
        print(f"  - {label:30s}: {status:20s} ({path})")
    return 0


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="sound-agent-cli")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check-paths", help="Check configured DAW, plugin, and sample paths")
    sub.add_parser("install-script", help="Symlink SoundDesignAgentOSC into Ableton Remote Scripts")
    sub.add_parser("install-skill", help="Symlink sound-designer skill into ~/.gemini/config/skills")
    sub.add_parser("ping-live", help="Ping Ableton Live 12 over OSC (Phase 1)")
    sub.add_parser("index", help="Run incremental hybrid library indexer (Phase 2)")

    args = parser.parse_args(argv)
    if args.command == "check-paths":
        raise SystemExit(check_paths())
    if args.command == "install-script":
        raise SystemExit(install_remote_script())
    if args.command == "install-skill":
        raise SystemExit(install_skill())
    print(f"'{args.command}' is scaffolded for implementation on the music laptop (see PLAN.md).")


if __name__ == "__main__":
    main()
