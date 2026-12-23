import os
from datetime import datetime, timezone
from dotenv import load_dotenv
from sqlalchemy import DateTime, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///pulseodds.db"))


class Base(DeclarativeBase):
    type_annotation_map = {datetime: DateTime(timezone=True)}


class MatchRow(Base):
    __tablename__ = "matches"
    key: Mapped[str] = mapped_column(primary_key=True)
    home: Mapped[str]
    away: Mapped[str]
    start_time: Mapped[datetime]
    status: Mapped[str | None]
    home_score: Mapped[int | None]
    away_score: Mapped[int | None]


class OddsRow(Base):
    __tablename__ = "odds"
    match_key: Mapped[str] = mapped_column(primary_key=True)
    bookmaker: Mapped[str] = mapped_column(primary_key=True)
    market: Mapped[str] = mapped_column(primary_key=True)
    selection: Mapped[str] = mapped_column(primary_key=True)
    price: Mapped[float]
    fetched_at: Mapped[datetime]


def init_db():
    Base.metadata.create_all(engine)


def save(matches, odds=()):
    """merge() inserts new rows and updates existing ones."""
    with Session(engine) as s:
        for m in matches:
            # Skip empty fields so the odds feed never wipes a score.
            s.merge(MatchRow(key=m.key, **m.model_dump(exclude_none=True)))
            s.flush()
        for o in odds:
            s.merge(OddsRow(**o.model_dump(), fetched_at=datetime.now(timezone.utc)))
            s.flush()
        s.commit()