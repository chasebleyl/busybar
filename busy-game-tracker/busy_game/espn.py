"""Reads live games from ESPN's public scoreboard, which is undocumented and may change."""

import http.client
import json
import urllib.request
from datetime import datetime

from .basketball import BasketballState
from .football import FootballState, Possession, Side
from .games import Game, League, Status
from .ports import FeedUnavailable
from .teams import TEAMS

SCOREBOARD = "https://site.api.espn.com/apis/site/v2/sports/{}/scoreboard"
PATHS = {League.NFL: "football/nfl", League.NBA: "basketball/nba"}
STATUSES = {"pre": Status.SCHEDULED, "in": Status.LIVE, "post": Status.OVER}
ABBREVIATIONS = {
    League.NFL: {},
    League.NBA: {"GS": "GSW", "NO": "NOP", "NY": "NYK", "SA": "SAS", "UTAH": "UTA", "WSH": "WAS"},
}
TIMEOUT_SECONDS = 8


class EspnFeed:
    def __init__(self, league):
        self.league = league

    def games(self, teams):
        try:
            return parse_games(self.league, _fetch(SCOREBOARD.format(PATHS[self.league])), teams)
        except (OSError, http.client.HTTPException) as error:
            raise FeedUnavailable(str(error)) from error
        except (LookupError, TypeError, ValueError, AttributeError) as error:
            raise FeedUnavailable(f"unexpected data from ESPN: {error!r}") from error


def parse_games(league, scoreboard, teams):
    games = []
    for event in scoreboard["events"]:
        sides = {side["homeAway"]: side for side in event["competitions"][0]["competitors"]}
        home, away = (_team(league, sides[side]) for side in ("home", "away"))
        if home and away and (home in teams or away in teams):
            games.append(_game(league, event, home, away, sides))
    return games


def _fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "busy-game/0.1"})
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return json.load(response)


def _team(league, side):
    abbreviation = side["team"].get("abbreviation")
    return TEAMS[league].get(ABBREVIATIONS[league].get(abbreviation, abbreviation))


def _game(league, event, home, away, sides):
    starts_at = datetime.strptime(event["date"], "%Y-%m-%dT%H:%M%z")
    status = STATUSES[event["status"]["type"]["state"]]
    state = STATES[league](event, sides) if status is Status.LIVE else None
    return Game(league, home, away, starts_at, status, state)


def _football_state(event, sides):
    situation = event["competitions"][0].get("situation") or {}
    return FootballState(*_score_and_clock(event, sides), _possession(situation, sides))


def _basketball_state(event, sides):
    return BasketballState(*_score_and_clock(event, sides))


STATES = {League.NFL: _football_state, League.NBA: _basketball_state}


def _score_and_clock(event, sides):
    status = event["status"]
    return int(sides["home"]["score"]), int(sides["away"]["score"]), status["period"], int(status["clock"])


def _possession(situation, sides):
    down = situation.get("down", 0)
    # Before a kickoff, ESPN can report first and 10 at the kicking spot, but without this text.
    if not (situation.get("possessionText") and 1 <= down <= 4):
        return None
    # ESPN counts yards from the home team's goal line.
    yards_from_home = situation["yardLine"]
    # After a kickoff, ESPN leaves possession blank until the next snap.
    team_id = situation.get("possession") or _team_after_last_play(situation)
    if team_id == sides["home"]["id"]:
        return Possession(Side.HOME, 100 - yards_from_home, down, situation["distance"])
    if team_id == sides["away"]["id"]:
        return Possession(Side.AWAY, yards_from_home, down, situation["distance"])
    return None


def _team_after_last_play(situation):
    end = (situation.get("lastPlay") or {}).get("end") or {}
    return (end.get("team") or {}).get("id")
