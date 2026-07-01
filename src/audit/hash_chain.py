"""해시 체인 감사 로그 (README §9.5) — Durability / 포렌식.

각 라운드 로그에 prev_hash / this_hash / seed 를 넣는다.
한 줄이라도 변조되면 체인이 깨지며 verify_chain() 이 이를 실연한다.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
from pathlib import Path
from typing import Any

from ..schemas import RoundLog

GENESIS = "0" * 64


class AuditLog:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._prev_hash = GENESIS
        self._records: list[dict[str, Any]] = []

    def append(self, log: RoundLog) -> str:
        payload = dataclasses.asdict(log)
        payload["prev_hash"] = self._prev_hash
        payload["this_hash"] = ""  # 해시 계산에서 제외
        digest = _hash_record(payload)
        payload["this_hash"] = digest
        self._prev_hash = digest
        self._records.append(payload)
        return digest

    def flush(self) -> None:
        with self.path.open("w", encoding="utf-8") as f:
            for rec in self._records:
                f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")


def _hash_record(payload: dict[str, Any]) -> str:
    body = dict(payload)
    body.pop("this_hash", None)
    blob = json.dumps(body, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def verify_chain(path: str | Path) -> bool:
    """저장된 JSONL 로그의 해시 체인 무결성을 검증한다."""
    prev = GENESIS
    with Path(path).open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                return False  # 변조로 라인이 손상되면 체인 무효
            if rec.get("prev_hash") != prev:
                return False
            expected = _hash_record(rec)
            if rec.get("this_hash") != expected:
                return False
            prev = rec["this_hash"]
    return True
