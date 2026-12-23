# PulseOdds

A small FastAPI service that collects English Premier League fixtures, live scores, and betting odds into a database, then exposes them over HTTP.

## How it works

- `collectors/espn.py` fetches match status and scores.
- `collectors/odds_api.py` fetches bookmaker prices.
- `poll.py` runs a loop that saves matches every 5 minutes and odds every 6 hours (72 cycles), to stay within the free tier of The Odds API.
- `db.py` merges rows so the same match from both sources shares one key (`home-away-date`).
- `api.py` serves the data.

Other scripts:

- `capture.py` — re-captures live API responses into `tests/fixtures/*_real.json`.
- `scrape.py` / `login.py` — standalone practice scripts for scraping quotes.toscrape.com; not part of the service.

## Setup

### Local (SQLite)

Requires Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file:

```env
ODDS_API_KEY=your_key_here
# Optional; defaults to sqlite:///pulseodds.db
# DATABASE_URL=sqlite:///pulseodds.db
```

Run the API:

```bash
uvicorn api:app --reload
```

In a second terminal, start the poller:

```bash
python poll.py
```

Run tests:

```bash
pytest
```

### Docker Compose (PostgreSQL)

Requires Docker with the Compose plugin. Make sure `.env` contains `ODDS_API_KEY`.

```bash
docker compose up --build
```

This starts:

- `db` — PostgreSQL 16
- `api` — FastAPI on http://localhost:8000
- `poller` — the polling loop

Stop with `docker compose down`. Add `-v` to also remove the database volume.

## API

- `GET /matches` — all stored matches ordered by start time.
- `GET /matches/{key}/odds` — all stored prices for a match (404 if unknown).
- `GET /docs` — interactive Swagger UI.

## Data sources

| Source | Used for | Auth |
| --- | --- | --- |
| [ESPN scoreboard API](https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/scoreboard) | Fixtures, kickoff times, match status, scores | None (public) |
| [The Odds API v4](https://api.the-odds-api.com/v4/sports/soccer_epl/odds) | Bookmaker odds (`h2h`, UK region) | `ODDS_API_KEY` |

Notes:

- The Odds API is free-tier friendly: requests are limited to `h2h` odds in the `uk` region, and the poller only refreshes odds every 6 hours. Keep `ODDS_API_KEY` in `.env` and never commit it; error logs intentionally omit the request URL so the key is not leaked.
- Match and odds records are joined by `Match.key` (normalized home/away names plus kickoff date). Name cleanup strips `FC`/`AFC` and normalizes `&` to `and`, so sources generally agree on the same fixture.
- The odds feed never overwrites existing scores; `None` fields are skipped when merging.
- Tests use checked-in sample payloads in `tests/fixtures/` and a separate `test.db`, so they do not hit the network or touch your real database.
