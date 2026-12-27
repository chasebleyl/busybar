from typing import Optional, Protocol

from .football import FootballGame
from .frame import Frame


class GameSource(Protocol):
    def current(self) -> Optional[FootballGame]:
        """Returns None once the game is over."""


class Display(Protocol):
    def show(self, frame: Frame) -> None:
        """Raises DisplayUnavailable when the frame could not be shown."""

    def clear(self) -> None:
        """Raises DisplayUnavailable when the display could not be cleared."""


class DisplayUnavailable(Exception):
    pass
