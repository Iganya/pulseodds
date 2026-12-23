from models import Match
from .http import get_json

URL = "https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/scoreboard"


def parse(data: dict) -> list[Match]:
    matches = []
    for event in data.get("events", []):
        teams = {c["homeAway"]: c for c in event["competitions"][0]["competitors"]}
        state = event["status"]["type"]["state"]  # pre, in or post
        started = state != "pre"
        matches.append(Match(
            home=teams["home"]["team"]["displayName"],
            away=teams["away"]["team"]["displayName"],
            start_time=event["date"],
            status=state,
            home_score=teams["home"].get("score") if started else None,
            away_score=teams["away"].get("score") if started else None,
        ))
    return matches


def fetch() -> list[Match]:
    return parse(get_json(URL))