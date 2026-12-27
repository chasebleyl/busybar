import logging
import time

from .football_display import render
from .ports import DisplayUnavailable

log = logging.getLogger("busy_game")


def track(source, display, interval_seconds, sleep=time.sleep):
    try:
        while game := source.current():
            try:
                display.show(render(game))
            except DisplayUnavailable as error:
                log.warning("game not shown: %s", error)
            sleep(interval_seconds)
    finally:
        try:
            display.clear()
        except DisplayUnavailable as error:
            log.warning("bar not cleared: %s", error)
