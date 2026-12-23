from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
import db


@asynccontextmanager
async def lifespan(app):
    db.init_db()
    yield


app = FastAPI(title="PulseOdds", lifespan=lifespan)


def to_dict(row):
    return {c.name: getattr(row, c.name) for c in row.__table__.columns}


@app.get("/matches")
def matches():
    with Session(db.engine) as s:
        rows = s.scalars(select(db.MatchRow).order_by(db.MatchRow.start_time))
        return [to_dict(r) for r in rows]


@app.get("/matches/{key}/odds")
def match_odds(key: str):
    with Session(db.engine) as s:
        if s.get(db.MatchRow, key) is None:
            raise HTTPException(404, "Match not found")
        rows = s.scalars(select(db.OddsRow).where(db.OddsRow.match_key == key))
        return [to_dict(r) for r in rows]