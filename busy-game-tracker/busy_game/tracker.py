import logging
from datetime import timedelta

from . import basketball_display, football_display
from .games import League
from .ports import DisplayUnavailable, FeedUnavailable
from .schedule import SOON_INTERVAL, next_check
from .subscriptions import pick_game

# Each returns the frames to alternate between.
RENDERERS = {League.NFL: football_display.render, League.NBA: basketball_display.render}
STALE_AFTER = timedelta(minutes=5)
REDRAW_INTERVAL = timedelta(seconds=10)
FLASH_SECONDS = 2

log = logging.getLogger("busy_game")


class Tracker:
    """Keeps the display on the highest-ranked team's live game."""

    def __init__(self, subscriptions, feeds, display):
        self.subscriptions = subscriptions
        self.display = display
        self.leagues = [
            _LeagueWatch(league, feeds[league], [s.team for s in subscriptions if s.league is league])
            for league in dict.fromkeys(s.league for s in subscriptions)
        ]
        self.shown = None
        self.redraw_at = None
        self.last_problem = None

    def tick(self, now):
        for league in self.leagues:
            league.refresh(now)
        game = pick_game(self.subscriptions, [game for league in self.leagues for game in league.fresh_games(now)])
        try:
            self._update_display(game, now)
            self.last_problem = None
        except DisplayUnavailable as error:
            if str(error) != self.last_problem:
                log.warning("display unavailable: %s", error)
            self.last_problem = str(error)

    def stop(self):
        if self.shown:
            self.shown = None
            try:
                self.display.clear()
            except DisplayUnavailable as error:
                log.warning("display not cleared: %s", error)

    def _update_display(self, game, now):
        if game is None:
            self.stop()
            return
        frame = _current_frame(RENDERERS[game.league](game), now)
        if frame != self.shown or now >= self.redraw_at:
            self.display.show(frame)
            self.shown = frame
            self.redraw_at = now + REDRAW_INTERVAL


def _current_frame(frames, now):
    return frames[int(now.timestamp() // FLASH_SECONDS) % len(frames)]


class _LeagueWatch:
    def __init__(self, league, feed, teams):
        self.league = league
        self.feed = feed
        self.teams = teams
        self.games = []
        self.fetched_at = None
        self.check_at = None
        self.failing = False

    def refresh(self, now):
        if self.check_at and now < self.check_at:
            return
        try:
            self.games = self.feed.games(self.teams)
            self.fetched_at = now
            self.check_at = next_check(self.games, now)
            self.failing = False
        except FeedUnavailable as error:
            if not self.failing:
                log.warning("%s feed unavailable, using last known games: %s", self.league.value, error)
            self.failing = True
            self.check_at = now + SOON_INTERVAL

    def fresh_games(self, now):
        return self.games if self.fetched_at and now - self.fetched_at < STALE_AFTER else []
