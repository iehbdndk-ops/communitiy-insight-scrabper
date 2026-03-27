from __future__ import annotations

import math
import re
from collections import defaultdict
from dataclasses import dataclass
from typing import Any

# Rule dictionaries kept as top-level constants for easy extension.
SIGNAL_RULES: dict[str, list[str]] = {
    "cost frustration": ["expensive", "costly", "too expensive", "overpriced"],
    "time waste": ["waste of time", "time consuming", "takes too long", "slow process"],
    "usability friction": [
        "annoying",
        "frustrating",
        "hard to use",
        "too many tools",
        "inefficient",
        "clunky",
    ],
}


@dataclass
class ScoredPost:
    id: str
    title: str
    subreddit: str
    permalink: str
    matches: list[str]
    frequency_score: int
    money_signal_score: int
    engagement_score: float
    total_score: float


def _normalize_text(title: str, selftext: str) -> str:
    text = f"{title} {selftext}".lower().strip()
    text = re.sub(r"\s+", " ", text)
    return text


def _match_signals(text: str) -> list[str]:
    matched: list[str] = []
    for label, phrases in SIGNAL_RULES.items():
        if any(phrase in text for phrase in phrases):
            matched.append(label)
    return matched


def _engagement(score: int, num_comments: int) -> float:
    # Lightweight log-scale to reduce outlier impact.
    return round(math.log1p(max(score, 0)) + math.log1p(max(num_comments, 0)), 4)


def score_posts(posts: list[dict[str, Any]]) -> tuple[list[ScoredPost], list[dict[str, Any]]]:
    scored_posts: list[ScoredPost] = []
    signal_agg: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"count": 0, "engagement_sum": 0.0, "example_titles": []}
    )

    for post in posts:
        combined = _normalize_text(post.get("title", ""), post.get("selftext", ""))
        matches = _match_signals(combined)
        if not matches:
            continue

        frequency_score = len(matches)
        money_signal_score = 1 if any(k in matches for k in ["cost frustration", "time waste", "usability friction"]) else 0
        engagement_score = _engagement(int(post.get("score", 0)), int(post.get("num_comments", 0)))
        total_score = round((frequency_score * 1.5) + (money_signal_score * 2.0) + engagement_score, 4)

        scored = ScoredPost(
            id=str(post.get("id", "")),
            title=str(post.get("title", "")),
            subreddit=str(post.get("subreddit", "")),
            permalink=str(post.get("permalink", "")),
            matches=matches,
            frequency_score=frequency_score,
            money_signal_score=money_signal_score,
            engagement_score=engagement_score,
            total_score=total_score,
        )
        scored_posts.append(scored)

        for label in matches:
            signal_agg[label]["count"] += 1
            signal_agg[label]["engagement_sum"] += engagement_score
            if len(signal_agg[label]["example_titles"]) < 3:
                signal_agg[label]["example_titles"].append(scored.title)

    top_signals: list[dict[str, Any]] = []
    for label, data in signal_agg.items():
        count = data["count"]
        avg_engagement = round(data["engagement_sum"] / count, 4) if count else 0.0
        top_signals.append(
            {
                "label": label,
                "count": count,
                "avg_engagement": avg_engagement,
                "example_titles": data["example_titles"],
            }
        )

    top_signals.sort(key=lambda x: (x["count"], x["avg_engagement"]), reverse=True)
    scored_posts.sort(key=lambda x: x.total_score, reverse=True)
    return scored_posts, top_signals
