from typing import Protocol

from .frame import Frame
from .games import Game, Team


class GameFeed(Protocol):
    """Supplies one league's games."""

    def games(self, teams: list[Team]) -> list[Game]:
        """Returns current and upcoming games involving any of the teams. Raises FeedUnavailable."""
        ...


class FeedUnavailable(Exception):
    pass


class Display(Protocol):
    def show(self, frame: Frame) -> None:
        """Raises DisplayUnavailable when the frame could not be shown."""

    def clear(self) -> None:
        """Raises DisplayUnavailable when the display could not be cleared."""


class DisplayUnavailable(Exception):
    pass
