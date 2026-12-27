"""The app's own description of a game. Every feed translates into this."""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional, Union

from .basketball import BasketballState
from .football import FootballState


class League(Enum):
    NFL = "nfl"
    NBA = "nba"


class Status(Enum):
    SCHEDULED = "scheduled"
    LIVE = "live"
    OVER = "over"


@dataclass(frozen=True)
class Team:
    abbreviation: str
    color: str


@dataclass(frozen=True)
class Game:
    """`state` is set while the game is live."""

    league: League
    home: Team
    away: Team
    starts_at: datetime
    status: Status
    state: Optional[Union[FootballState, BasketballState]] = None
