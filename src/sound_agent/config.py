"""Centralized configuration and mount-aware path resolution."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # Allows zero-dependency config checks before `uv sync`
    def load_dotenv(dotenv_path: Path | None = None, override: bool = False) -> bool:  # type: ignore[misc]
        target = dotenv_path or Path(".env")
        if not target.exists():
            return False
        for raw_line in target.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip("'\"")
            if override or key not in os.environ:
                os.environ[key] = val
        return True


def _resolve_ni_root(configured: str) -> Path:
    """Resolve Native Instruments external library root across /Samples and /Volumes/Samples."""
    primary = Path(configured).expanduser()
    if primary.exists():
        return primary
    if configured.startswith("/Samples"):
        volumes_alt = Path("/Volumes" + configured)
        if volumes_alt.exists():
            return volumes_alt
    return primary


@dataclass(slots=True)
class AgentConfig:
    """Runtime settings for indexing, OSC communication, and multimodal analysis."""

    ableton_user_library: Path = field(
        default_factory=lambda: Path(
            os.getenv("SOUND_AGENT_ABLETON_USER_LIBRARY", "~/Music/Ableton/User Library")
        ).expanduser()
    )
    splice_root: Path = field(
        default_factory=lambda: Path(
            os.getenv("SOUND_AGENT_SPLICE_ROOT", "~/Splice/sounds")
        ).expanduser()
    )
    ni_libraries_root: Path = field(
        default_factory=lambda: _resolve_ni_root(
            os.getenv("SOUND_AGENT_NI_LIBRARIES_ROOT", "/Samples/NI_Libraries")
        )
    )
    vital_root: Path = field(
        default_factory=lambda: Path(
            os.getenv("SOUND_AGENT_VITAL_ROOT", "~/Music/Vital")
        ).expanduser()
    )
    vst3_root: Path = field(
        default_factory=lambda: Path(
            os.getenv("SOUND_AGENT_VST3_ROOT", "/Library/Audio/Plug-Ins/VST3")
        ).expanduser()
    )
    user_vst3_root: Path = field(
        default_factory=lambda: Path("~/Library/Audio/Plug-Ins/VST3").expanduser()
    )
    ableton_db_dir: Path = field(
        default_factory=lambda: Path(
            os.getenv(
                "SOUND_AGENT_ABLETON_DB_DIR",
                "~/Library/Application Support/Ableton/Live Database",
            )
        ).expanduser()
    )
    komplete_db_path: Path = field(
        default_factory=lambda: Path(
            os.getenv(
                "SOUND_AGENT_KOMPLETE_DB",
                "~/Library/Application Support/Native Instruments/Komplete Kontrol/komplete.db3",
            )
        ).expanduser()
    )
    data_dir: Path = field(
        default_factory=lambda: Path(
            os.getenv("SOUND_AGENT_DATA_DIR", "~/.sound-design-agent")
        ).expanduser()
    )
    osc_host: str = field(default_factory=lambda: os.getenv("SOUND_AGENT_OSC_HOST", "127.0.0.1"))
    osc_send_port: int = field(
        default_factory=lambda: int(os.getenv("SOUND_AGENT_OSC_SEND_PORT", "11000"))
    )
    osc_recv_port: int = field(
        default_factory=lambda: int(os.getenv("SOUND_AGENT_OSC_RECV_PORT", "11001"))
    )
    embedding_backend: str = field(
        default_factory=lambda: os.getenv("SOUND_AGENT_EMBEDDING_BACKEND", "clap").lower()
    )
    gemini_api_key: str | None = field(default_factory=lambda: os.getenv("GEMINI_API_KEY"))
    gemini_model: str = field(
        default_factory=lambda: os.getenv("SOUND_AGENT_GEMINI_MODEL", "gemini-2.5-pro")
    )

    @property
    def sqlite_path(self) -> Path:
        return self.data_dir / "catalog.db"

    @property
    def lancedb_dir(self) -> Path:
        return self.data_dir / "lancedb"

    @property
    def previews_dir(self) -> Path:
        return self.data_dir / "previews"

    @property
    def templates_dir(self) -> Path:
        return self.ableton_user_library / "Presets" / "Instruments" / "SoundDesignAgent"

    @property
    def remote_scripts_dir(self) -> Path:
        return self.ableton_user_library / "Remote Scripts"

    def ensure_data_dirs(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.lancedb_dir.mkdir(parents=True, exist_ok=True)
        self.previews_dir.mkdir(parents=True, exist_ok=True)

    def sample_roots(self) -> dict[str, Path]:
        """Named sample scan roots for mount-safe incremental indexing."""
        return {
            "splice": self.splice_root,
            "ableton_user_library": self.ableton_user_library,
            "ni_external": self.ni_libraries_root,
        }


def load_config(env_file: Path | None = None) -> AgentConfig:
    """Load environment variables from .env (if present) and construct AgentConfig."""
    load_dotenv(dotenv_path=env_file, override=False)
    return AgentConfig()
