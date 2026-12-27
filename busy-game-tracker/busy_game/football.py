from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Side(Enum):
    HOME = "home"
    AWAY = "away"


@dataclass(frozen=True)
class Possession:
    side: Side
    yards_to_score: int
    down: int
    yards_to_first_down: int


@dataclass(frozen=True)
class FootballState:
    home_score: int
    away_score: int
    period: int
    seconds_left: int
    possession: Optional[Possession]
