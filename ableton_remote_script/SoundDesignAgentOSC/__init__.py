"""SoundDesignAgentOSC — Ableton Live 12 Suite Control Surface entry point (Phase 1).

Must only import Python 3.11 stdlib and Ableton Live / _Framework modules.
"""

from __future__ import annotations


def create_instance(c_instance):  # noqa: ANN001, ANN201
    """Called by Ableton Live when SoundDesignAgentOSC is selected as a Control Surface."""
    from .manager import SoundDesignAgentSurface

    return SoundDesignAgentSurface(c_instance)
