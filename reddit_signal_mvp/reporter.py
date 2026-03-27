from __future__ import annotations

import json
from typing import Any


def _build_summary(top_signals: list[dict[str, Any]]) -> list[str]:
    labels = {signal.get("label", "") for signal in top_signals}
    summary: list[str] = []

    if "cost frustration" in labels:
        summary.append("비용 관련 불만이 반복적으로 관찰됨")
    if "time waste" in labels or "usability friction" in labels:
        summary.append("시간 낭비/복잡성 관련 표현이 자주 등장함")
    if not summary:
        summary.append("뚜렷한 고우선순위 신호가 아직 많지 않음")

    return summary


def build_report(
    subreddit: str,
    post_count: int,
    top_signals: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "source": "reddit",
        "subreddit": subreddit,
        "post_count": post_count,
        "top_signals": top_signals,
        "summary": _build_summary(top_signals),
    }


def save_report(report: dict[str, Any], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)


def print_console_summary(report: dict[str, Any]) -> None:
    subreddit = report.get("subreddit", "")
    post_count = report.get("post_count", 0)
    top_signals = report.get("top_signals", [])

    print(f"collected {post_count} posts from r/{subreddit}")
    print(f"detected {len(top_signals)} high-priority signals")
    if top_signals:
        print(f"top signal: {top_signals[0].get('label', 'n/a')}")
    else:
        print("top signal: n/a")
