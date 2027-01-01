"""FastMCP server shell for the Ableton Live 12 Sound Design Agent.

Full tool implementations are scheduled across Phases 1-5 on the music laptop (see PLAN.md).
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP
from sound_agent.config import load_config

mcp = FastMCP("ableton-sound-designer")


@mcp.tool()
def get_agent_environment_status() -> dict[str, object]:
    """Return configured sample/VST/Ableton paths and whether each root is currently mounted."""
    cfg = load_config()
    roots = {
        "ableton_user_library": cfg.ableton_user_library,
        "splice_root": cfg.splice_root,
        "ni_libraries_root": cfg.ni_libraries_root,
        "vital_root": cfg.vital_root,
        "vst3_root": cfg.vst3_root,
        "ableton_db_dir": cfg.ableton_db_dir,
        "komplete_db_path": cfg.komplete_db_path,
    }
    return {
        "osc_target": f"{cfg.osc_host}:{cfg.osc_send_port}",
        "embedding_backend": cfg.embedding_backend,
        "gemini_key_configured": bool(cfg.gemini_api_key),
        "paths": {
            name: {"path": str(path), "available": path.exists()}
            for name, path in roots.items()
        },
    }


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
