"""Placeholder ControlSurface manager to be expanded in Phase 1 on the music laptop."""

from __future__ import annotations

try:
    from _Framework.ControlSurface import ControlSurface
except ImportError:  # Outside Ableton Live (e.g., unit tests)
    class ControlSurface:  # type: ignore[no-redef]
        def __init__(self, c_instance=None) -> None:  # noqa: ANN001
            self.c_instance = c_instance

        def log_message(self, msg: str) -> None:
            pass

        def disconnect(self) -> None:
            pass


class SoundDesignAgentSurface(ControlSurface):
    """Ableton Live 12 Control Surface bridging LOM operations over local UDP OSC."""

    def __init__(self, c_instance) -> None:  # noqa: ANN001
        super().__init__(c_instance)
        self.log_message("SoundDesignAgentOSC initialized (shell).")
