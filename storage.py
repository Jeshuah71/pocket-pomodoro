from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any
import json
from datetime import datetime, timezone


@dataclass(frozen=True)
class SessionRecord:
    kind: str  # "focus" | "short_break" | "long_break"
    minutes: int
    completed_at_utc: str  # ISO string


def default_log_path() -> Path:
    return Path.home() / ".pocket_pomodoro" / "sessions.json"


def load_records(path: Path) -> list[SessionRecord]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    records: list[SessionRecord] = []
    for item in data:
        records.append(SessionRecord(**item))
    return records


def append_record(path: Path, record: SessionRecord) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    records = load_records(path)
    records.append(record)
    path.write_text(json.dumps([asdict(r) for r in records], indent=2), encoding="utf-8")


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
