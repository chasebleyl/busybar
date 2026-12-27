import json
from dataclasses import dataclass

from .games import League, Status, Team
from .teams import TEAMS


class InvalidSettings(Exception):
    pass


@dataclass(frozen=True)
class Subscription:
    league: League
    team: Team


def load_subscriptions(path):
    """Returns the followed teams, highest priority first."""
    try:
        entries = json.loads(path.read_text())
        return [_subscription(entry["league"], entry["team"]) for entry in entries]
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise InvalidSettings(f"{path.name}: {error!r}") from error


def pick_game(subscriptions, games):
    """Returns the live game of the highest-ranked team, or None."""
    for subscription in subscriptions:
        for game in games:
            if (
                game.status is Status.LIVE
                and game.league is subscription.league
                and subscription.team in (game.home, game.away)
            ):
                return game
    return None


def _subscription(league_name, abbreviation):
    league = League(league_name)
    if abbreviation not in TEAMS[league]:
        raise ValueError(f"no {league_name} team called {abbreviation}")
    return Subscription(league, TEAMS[league][abbreviation])
