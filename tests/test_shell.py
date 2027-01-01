"""Smoke tests for the lightweight repository shell."""

from __future__ import annotations

import os
from pathlib import Path
import unittest
from unittest.mock import patch

from sound_agent.config import load_config


class TestShellSetup(unittest.TestCase):
    def test_remote_script_imports_outside_ableton(self) -> None:
        from SoundDesignAgentOSC import create_instance

        surface = create_instance(c_instance=object())
        self.assertIsNotNone(surface)

    def test_config_and_handoff_docs_present(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        self.assertTrue((repo_root / "PLAN.md").exists())
        self.assertTrue((repo_root / "AGENTS.md").exists())
        self.assertTrue((repo_root / "LICENSE").exists())
        self.assertTrue((repo_root / "skills" / "sound-designer" / "SKILL.md").exists())

        with patch.dict(
            os.environ,
            {
                "SOUND_AGENT_NI_LIBRARIES_ROOT": "/Samples/NI_Libraries",
                "SOUND_AGENT_SPLICE_ROOT": "~/Splice/sounds",
            },
            clear=False,
        ):
            cfg = load_config()
            self.assertTrue(str(cfg.splice_root).endswith("Splice/sounds"))
            self.assertFalse(str(cfg.splice_root).startswith("~"))
            self.assertIn("NI_Libraries", str(cfg.ni_libraries_root))
            self.assertEqual(
                set(cfg.sample_roots().keys()),
                {"splice", "ableton_user_library", "ni_external"},
            )


if __name__ == "__main__":
    unittest.main()
