from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Side(Enum):
    LEFT = "left"
    RIGHT = "right"


@dataclass(frozen=True)
class Team:
    abbreviation: str
    color: str


@dataclass(frozen=True)
class Possession:
    side: Side
    yards_to_score: int
    down: int
    yards_to_first_down: int


@dataclass(frozen=True)
class FootballGame:
    left: Team
    right: Team
    left_score: int
    right_score: int
    period: int
    seconds_left: int
    possession: Optional[Possession]
