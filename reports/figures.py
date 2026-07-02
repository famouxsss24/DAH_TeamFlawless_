"""보고서 정적 그림 생성기 (README §10.1, Must).

`round_logs.jsonl`/`summary.json`을 읽어 seed 고정 PNG를 뽑는다.
matplotlib만 사용해 Streamlit 없이도 보고서가 완성되게 한다.

실행:
    python reports/figures.py --run-dir reports/run --out-dir reports/figures
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

VERDICT_COLOR = {
    "BLUE": "#2E7D32",
    "BLUE_RECOVERY": "#66BB6A",
    "RED_BREACH": "#C62828",
    "RED_ATTRITION": "#EF6C00",
    "DRAW": "#9E9E9E",
}


def load_round_logs(run_dir: Path) -> list[dict[str, Any]]:
    path = run_dir / "round_logs.jsonl"
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load_summary(run_dir: Path) -> dict[str, Any]:
    path = run_dir / "summary.json"
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def fig_score_board(rounds: list[dict[str, Any]], out_path: Path) -> None:
    """라운드별 승자·지표 (Must)."""
    fig, ax = plt.subplots(figsize=(max(6, len(rounds) * 0.6), 4))
    xs = [r["round"] for r in rounds]
    colors = [VERDICT_COLOR.get(r["score"]["verdict"], "#9E9E9E") for r in rounds]
    ax.bar(xs, [1] * len(rounds), color=colors, width=0.8)
    for r, x in zip(rounds, xs):
        ax.text(x, 0.5, r["attack"]["name"], ha="center", va="center",
                 rotation=90, fontsize=7, color="white")
    ax.set_xticks(xs)
    ax.set_yticks([])
    ax.set_xlabel("round")
    ax.set_title("라운드별 점수판 (verdict)")
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in VERDICT_COLOR.values()]
    ax.legend(handles, VERDICT_COLOR.keys(), loc="upper center",
               bbox_to_anchor=(0.5, -0.15), ncol=len(VERDICT_COLOR))
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def fig_world_observed_diff(rounds: list[dict[str, Any]], out_path: Path) -> None:
    """공격 3종별 World vs Observed diff, 조작 필드 빨강 강조 (Must).

    필드 값이 숫자/문자열 혼재하고 world·observed 키 이름이 다를 수 있어(예:
    TIME_DESYNC_REPLAY의 expected_sequence_number ↔ sequence_number) 막대그래프 대신
    표로 렌더링한다.
    """
    first_by_attack: dict[str, dict[str, Any]] = {}
    for r in rounds:
        name = r["attack"]["name"]
        if name not in first_by_attack and r.get("world_observed_diff"):
            first_by_attack[name] = r

    attacks = sorted(first_by_attack)
    rows: list[list[str]] = []
    row_colors: list[str] = []
    for name in attacks:
        diff = first_by_attack[name]["world_observed_diff"]
        trusted, observed = diff["trusted"], diff["observed"]
        keys = sorted(set(trusted) | set(observed))
        for k in keys:
            t_val = trusted.get(k, "(N/A)")
            o_val = observed.get(k, "(N/A)")
            rows.append([name, diff["domain"], k, str(t_val), str(o_val)])
            row_colors.append("#FFCDD2" if t_val != o_val else "#FFFFFF")

    fig, ax = plt.subplots(figsize=(10, 0.5 * (len(rows) + 1) + 1))
    ax.axis("off")
    table = ax.table(
        cellText=rows,
        colLabels=["공격", "domain", "필드", "world (trusted)", "blue_observed"],
        loc="center",
        cellLoc="left",
    )
    for i, color in enumerate(row_colors, start=1):
        for j in range(5):
            table[i, j].set_facecolor(color)
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.auto_set_column_width(col=list(range(5)))
    ax.set_title("World vs Observed diff — 공격 3종 최초 발생 라운드 (불일치 빨강)", pad=20)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def fig_detect_contain_recover(rounds: list[dict[str, Any]], out_path: Path) -> None:
    """공격별 탐지·격리·복구 증거 표 (Must, docs/attack_mapping.md §5 근거)."""
    first_by_attack: dict[str, dict[str, Any]] = {}
    for r in rounds:
        name = r["attack"]["name"]
        if name not in first_by_attack:
            first_by_attack[name] = r

    rows = []
    for name, r in sorted(first_by_attack.items()):
        report = r["report"]
        detect = ", ".join(sorted({t for th in report["threats"] for t in th["tags"]})) or "(미탐지)"
        contain = ", ".join(a["action"] for a in report["actions"]) or "(격리 없음)"
        recover = r["score"]["verdict"]
        rows.append([name, detect, contain, recover])

    fig, ax = plt.subplots(figsize=(10, 0.6 * (len(rows) + 1) + 1))
    ax.axis("off")
    table = ax.table(
        cellText=rows,
        colLabels=["공격", "Detect (태그)", "Contain (조치)", "Recover (verdict)"],
        loc="center",
        cellLoc="left",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.auto_set_column_width(col=list(range(4)))
    ax.set_title("Detect / Contain / Recover — 공격 3종 최초 발생 라운드 증거", pad=20)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def fig_availability_curve(rounds: list[dict[str, Any]], out_path: Path) -> None:
    """availability 하락 곡선 — 피로스의 승리(과방어 소모) 근거 (Should)."""
    xs = [r["round"] for r in rounds]
    avail = [r["score"]["availability"] for r in rounds]
    trust = [r["score"]["trust_budget"] for r in rounds]

    fig, ax = plt.subplots(figsize=(max(6, len(rounds) * 0.5), 4))
    ax.plot(xs, avail, marker="o", label="availability", color="#1976D2")
    ax.plot(xs, trust, marker="s", label="trust_budget", color="#EF6C00")
    ax.axhline(0.5, color="#C62828", linestyle="--", linewidth=1, label="AVAIL_FLOOR (0.5)")
    ax.set_xlabel("round")
    ax.set_ylim(0, 1.05)
    ax.set_title("availability / trust_budget 추이")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def generate_all(run_dir: Path, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    rounds = load_round_logs(run_dir)

    outputs = [
        (fig_score_board, "score_board.png"),
        (fig_world_observed_diff, "world_observed_diff.png"),
        (fig_detect_contain_recover, "detect_contain_recover.png"),
        (fig_availability_curve, "availability_curve.png"),
    ]
    produced = []
    for fn, filename in outputs:
        out_path = out_dir / filename
        fn(rounds, out_path)
        produced.append(out_path)
    return produced


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, default=Path("reports/run"))
    parser.add_argument("--out-dir", type=Path, default=Path("reports/figures"))
    args = parser.parse_args()

    produced = generate_all(args.run_dir, args.out_dir)
    for p in produced:
        print(f"[figures] wrote {p}")


if __name__ == "__main__":
    main()
