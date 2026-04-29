from pathlib import Path

from app.db import models  # noqa: F401  - register models with metadata
from app.db.base import Base
from app.db.session import engine

DATA_DIRS = ("resumes", "uploads", "outputs")


def _data_root() -> Path:
    return Path(__file__).resolve().parents[2] / "data"


def init_db() -> None:
    root = _data_root()
    root.mkdir(parents=True, exist_ok=True)
    for sub in DATA_DIRS:
        (root / sub).mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
