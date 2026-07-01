"""§9.4 강제: 동일 seed → 동일 JSONL 로그 + 해시 체인 무결성."""
from __future__ import annotations

from pathlib import Path

from src.audit.hash_chain import verify_chain
from src.config import Config
from src.main import run


def _run(out: Path, seed: int) -> str:
    out.mkdir(parents=True, exist_ok=True)
    run(Config(seed=seed, n_rounds=8), "realistic", out)
    return (out / "round_logs.jsonl").read_text(encoding="utf-8")


def test_same_seed_same_log(tmp_path):
    a = _run(tmp_path / "a", 42)
    b = _run(tmp_path / "b", 42)
    assert a == b


def test_different_seed_differs(tmp_path):
    a = _run(tmp_path / "a", 42)
    b = _run(tmp_path / "b", 7)
    assert a != b


def test_hash_chain_valid(tmp_path):
    _run(tmp_path / "run", 42)
    assert verify_chain(tmp_path / "run" / "round_logs.jsonl") is True


def test_hash_chain_detects_tamper(tmp_path):
    _run(tmp_path / "run", 42)
    log = tmp_path / "run" / "round_logs.jsonl"
    lines = log.read_text(encoding="utf-8").splitlines()
    # 첫 줄의 마지막 5글자를 변조하면 체인이 깨져야 한다.
    lines[0] = lines[0][:-5] + "XXXXX"
    log.write_text("\n".join(lines) + "\n", encoding="utf-8")
    assert verify_chain(log) is False
