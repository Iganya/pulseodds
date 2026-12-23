from datetime import datetime
from pydantic import BaseModel, Field


class Match(BaseModel):
    home: str
    away: str
    start_time: datetime
    status: str | None = None
    home_score: int | None = None
    away_score: int | None = None

    @property
    def key(self) -> str:
        """Same match from different sources gets the same key."""
        return f"{clean(self.home)}-{clean(self.away)}-{self.start_time:%Y%m%d}"


class Odds(BaseModel):
    match_key: str
    bookmaker: str
    market: str
    selection: str
    price: float = Field(gt=1)


def clean(name: str) -> str:
    words = name.lower().replace("&", "and").split()
    return "".join(w for w in words if w not in {"fc", "afc"})