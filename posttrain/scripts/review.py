"""Suggest reviews by active study days, without changing learning state."""
from datetime import date
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1] / "learning"


def due(root):
    days = {date.fromisoformat(p.stem) for p in (root / "sessions").glob("????-??-??.md")
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", p.stem) and p.stat().st_size}
    days.add(date.today())
    rows = []
    for line in (root / "COACH.md").read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        topic, when, evidence, interval, probe = [s.strip() for s in line.strip("|").split("|")]
        if when in ("最近证据日期", "---"):
            continue
        elapsed = int(interval) if when == "历史" else sum(d > date.fromisoformat(when) for d in days)
        if elapsed >= int(interval):
            rows.append((elapsed - int(interval), f"{topic}（{evidence}）→ {probe}"))
    return [note for _, note in sorted(rows, key=lambda row: -row[0])]


if __name__ == "__main__":
    try:
        print("\n".join(due(ROOT)) or "没有到期复测")
    except (ValueError, OSError) as error:
        sys.exit(f"请核对 COACH.md 和学习日期 {error}")
