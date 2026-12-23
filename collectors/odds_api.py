import os
from models import Match, Odds
from .http import get_json

URL = "https://api.the-odds-api.com/v4/sports/soccer_epl/odds"


def parse(data: list) -> tuple[list[Match], list[Odds]]:
    matches, odds = [], []
    for event in data:
        match = Match(home=event["home_team"], away=event["away_team"],
                      start_time=event["commence_time"])
        matches.append(match)
        for book in event["bookmakers"]:
            for market in book["markets"]:
                for outcome in market["outcomes"]:
                    odds.append(Odds(match_key=match.key, bookmaker=book["key"],
                                     market=market["key"], selection=outcome["name"],
                                     price=outcome["price"]))
    return matches, odds


def fetch() -> tuple[list[Match], list[Odds]]:
    key = os.environ["ODDS_API_KEY"]
    return parse(get_json(URL, {"apiKey": key, "regions": "uk", "markets": "h2h"}))