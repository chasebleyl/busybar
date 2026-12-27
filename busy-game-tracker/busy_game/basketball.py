from dataclasses import dataclass


@dataclass(frozen=True)
class BasketballState:
    home_score: int
    away_score: int
    period: int
    seconds_left: int
