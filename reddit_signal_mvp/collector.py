from __future__ import annotations

import json
import os
import time
from typing import Any

import requests

REDDIT_TOKEN_URL = "https://www.reddit.com/api/v1/access_token"
REDDIT_LISTING_URL = "https://oauth.reddit.com/r/{subreddit}/{sort}"
DEFAULT_USER_AGENT = "reddit-signal-mvp/0.1"


def _load_reddit_credentials() -> tuple[str, str, str]:
    client_id = os.getenv("REDDIT_CLIENT_ID", "").strip()
    client_secret = os.getenv("REDDIT_CLIENT_SECRET", "").strip()
    user_agent = os.getenv("REDDIT_USER_AGENT", DEFAULT_USER_AGENT).strip()

    if not client_id or not client_secret:
        raise RuntimeError(
            "Missing Reddit API credentials. Please set REDDIT_CLIENT_ID and "
            "REDDIT_CLIENT_SECRET in your environment (.env supported)."
        )

    return client_id, client_secret, user_agent


def _get_access_token(client_id: str, client_secret: str, user_agent: str) -> str:
    response = requests.post(
        REDDIT_TOKEN_URL,
        auth=(client_id, client_secret),
        data={"grant_type": "client_credentials"},
        headers={"User-Agent": user_agent},
        timeout=20,
    )
    response.raise_for_status()

    payload = response.json()
    token = payload.get("access_token")
    if not token:
        raise RuntimeError("Failed to fetch Reddit access token.")
    return str(token)


def _normalize_post(child: dict[str, Any]) -> dict[str, Any]:
    data = child.get("data", {})
    return {
        "id": data.get("id", ""),
        "title": data.get("title", ""),
        "selftext": data.get("selftext", ""),
        "score": int(data.get("score", 0) or 0),
        "num_comments": int(data.get("num_comments", 0) or 0),
        "created_utc": int(data.get("created_utc", 0) or 0),
        "created_iso": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(data.get("created_utc", 0) or 0)),
        "subreddit": data.get("subreddit", ""),
        "permalink": f"https://reddit.com{data.get('permalink', '')}",
    }


def collect_posts(subreddit: str, limit: int = 20, sort: str = "new") -> list[dict[str, Any]]:
    client_id, client_secret, user_agent = _load_reddit_credentials()
    token = _get_access_token(client_id, client_secret, user_agent)

    response = requests.get(
        REDDIT_LISTING_URL.format(subreddit=subreddit, sort=sort),
        params={"limit": limit},
        headers={
            "Authorization": f"Bearer {token}",
            "User-Agent": user_agent,
        },
        timeout=20,
    )
    response.raise_for_status()

    payload = response.json()
    children = payload.get("data", {}).get("children", [])
    return [_normalize_post(child) for child in children]


def save_raw_posts(posts: list[dict[str, Any]], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(posts, f, ensure_ascii=False, indent=2)
