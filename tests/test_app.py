import json
import os
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///test.db"  # never touch your real data

from fastapi.testclient import TestClient
import db
from api import app
from collectors import espn, odds_api

FIXTURES = Path(__file__).parent / "fixtures"


def load(name):
    return json.loads((FIXTURES / name).read_text())


def test_parsers_agree_on_match_key():
    scores = espn.parse(load("espn.json"))
    matches, odds = odds_api.parse(load("odds.json"))
    assert scores[0].key == matches[0].key
    assert scores[0].home_score == 2
    assert len(odds) == 3


def test_save_twice_and_read_back():
    db.Base.metadata.drop_all(db.engine)
    db.init_db()
    scores = espn.parse(load("espn.json"))
    matches, odds = odds_api.parse(load("odds.json"))
    for _ in range(2):
        db.save(scores)
        db.save(matches, odds)
    client = TestClient(app)
    rows = client.get("/matches").json()
    assert len(rows) == 1 and rows[0]["home_score"] == 2
    assert len(client.get(f"/matches/{rows[0]['key']}/odds").json()) == 3
    assert client.get("/matches/nothing/odds").status_code == 404