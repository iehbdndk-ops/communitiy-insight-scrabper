from __future__ import annotations

import argparse
import os
import sys

from collector import collect_posts, save_raw_posts
from reporter import build_report, print_console_summary, save_report
from scorer import score_posts
from utils import ensure_data_dir, load_dotenv

DEFAULT_SUBREDDIT = "startups"
DEFAULT_LIMIT = 20
DATA_DIR = "data"
RAW_POSTS_PATH = os.path.join(DATA_DIR, "raw_posts.json")
REPORT_PATH = os.path.join(DATA_DIR, "report.json")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Reddit signal MVP runner")
    parser.add_argument("--subreddit", default=DEFAULT_SUBREDDIT, help="Subreddit name (without r/)")
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT, help="Number of posts to collect")
    parser.add_argument("--sort", choices=["new", "hot", "top"], default="new", help="Listing sort order")
    return parser.parse_args()


def run() -> int:
    args = parse_args()
    load_dotenv()
    ensure_data_dir(DATA_DIR)

    try:
        posts = collect_posts(subreddit=args.subreddit, limit=args.limit, sort=args.sort)
    except Exception as exc:
        print(f"[ERROR] failed to collect posts: {exc}")
        print(
            "Hint: create a Reddit app and set REDDIT_CLIENT_ID / REDDIT_CLIENT_SECRET "
            "(and optional REDDIT_USER_AGENT) in your environment or .env file."
        )
        return 1

    save_raw_posts(posts, RAW_POSTS_PATH)

    _, top_signals = score_posts(posts)
    report = build_report(subreddit=args.subreddit, post_count=len(posts), top_signals=top_signals)
    save_report(report, REPORT_PATH)

    print_console_summary(report)
    return 0


if __name__ == "__main__":
    sys.exit(run())
