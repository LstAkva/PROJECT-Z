"""Real catalogue numbers for the homepage ("13 to'plam · 317 savol"): only what the Arena lists, i.e. the latest
published version of each pack, minus unlisted ones. Kept in memory for a few minutes, because the homepage is
not cached by the browser and the counts change only when a pack is published."""
import time
from typing import Dict, Optional

from sqlalchemy.orm import Session

from models import QuizVersion

CACHE_SECONDS = 600
_cache: Dict[str, object] = {"at": 0.0, "value": None}


def _question_count(version: QuizVersion) -> int:
    rounds = (version.published_manifest or {}).get("rounds")
    if rounds:
        return sum(len(r.get("questions", [])) for r in rounds)
    return sum(len(r.round_questions) for r in version.rounds)


def catalog_stats(db: Session, now: Optional[float] = None) -> Dict[str, int]:
    now = time.monotonic() if now is None else now
    cached = _cache["value"]
    if cached is not None and now - float(_cache["at"]) < CACHE_SECONDS:
        return cached  # type: ignore[return-value]
    latest: Dict[int, QuizVersion] = {}
    for v in (db.query(QuizVersion).filter(QuizVersion.status == "published")
              .order_by(QuizVersion.quiz_id.asc(), QuizVersion.version_number.desc())):
        latest.setdefault(v.quiz_id, v)
    listed = [v for v in latest.values() if (v.published_manifest or {}).get("visibility") != "unlisted"]
    value = {"packs": len(listed), "questions": sum(_question_count(v) for v in listed)}
    _cache.update(at=now, value=value)
    return value


def clear_cache() -> None:
    _cache.update(at=0.0, value=None)
