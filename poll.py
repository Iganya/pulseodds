import logging
import time
import db
from collectors import espn, odds_api

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("pulseodds")


def run_once(include_odds: bool):
    try:
        matches = espn.fetch()
        db.save(matches)
        log.info("ESPN: saved %d matches", len(matches))
    except Exception as error:
        log.error("ESPN failed: %s", type(error).__name__)
    if include_odds:
        try:
            matches, odds = odds_api.fetch()
            db.save(matches, odds)
            log.info("Odds API: saved %d prices", len(odds))
        except Exception as error:
            log.error("Odds API failed: %s", type(error).__name__)


if __name__ == "__main__":
    db.init_db()
    cycle = 0
    while True:
        # Scores every 5 minutes, odds every 6 hours to protect your free credits.
        run_once(include_odds=cycle % 72 == 0)
        cycle += 1
        time.sleep(300)