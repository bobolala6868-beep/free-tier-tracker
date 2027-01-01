#!/usr/bin/env python3
"""Track free-tier services, trial expirations, and renewal dates.

Storage is a plain JSON file (default: ~/.free-tier-tracker.json).
No third-party dependencies; Python 3.10+ standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path


def default_file() -> Path:
    env = os.environ.get("FREE_TIER_TRACKER_FILE")
    return Path(env) if env else Path.home() / ".free-tier-tracker.json"


def load(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, list):
        raise ValueError(f"{path} must contain a JSON list")
    return data


def save(path: Path, items: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(items, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def parse_date(value: str) -> date:
    return date.fromisoformat(value)  # raises ValueError on bad input


def days_left(item: dict, today: date) -> int:
    return (parse_date(item["expires"]) - today).days


def format_item(item: dict, today: date) -> str:
    left = days_left(item, today)
    when = f"{left} days" if left >= 0 else f"expired {-left} days ago"
    cost = item.get("cost_after")
    cost_text = f"  ${cost:.2f}/mo after trial" if cost is not None else ""
    note = f"  — {item['note']}" if item.get("note") else ""
    return f"{item['expires']}  ({when})  {item['name']}{cost_text}{note}"


def resolve_file(args: argparse.Namespace) -> Path:
    chosen = getattr(args, "file_sub", None) or getattr(args, "file_global", None)
    return Path(chosen) if chosen else default_file()


def cmd_add(args: argparse.Namespace) -> int:
    parse_date(args.expires)  # validate early
    path = resolve_file(args)
    items = load(path)
    items.append(
        {
            "name": args.name,
            "expires": args.expires,
            "cost_after": args.cost_after,
            "note": args.note or "",
        }
    )
    save(path, items)
    print(f"Added {args.name!r} expiring {args.expires} to {path}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    path = resolve_file(args)
    items = sorted(load(path), key=lambda i: i["expires"])
    if not items:
        print("No services tracked yet. Add one with: tracker.py add NAME --expires YYYY-MM-DD")
        return 0
    today = date.today()
    for item in items:
        print(format_item(item, today))
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    path = resolve_file(args)
    today = date.today()
    due = [
        item
        for item in sorted(load(path), key=lambda i: i["expires"])
        if days_left(item, today) <= args.days
    ]
    if not due:
        print(f"Nothing expiring within {args.days} days.")
        return 0
    print(f"Expiring within {args.days} days:")
    for item in due:
        print("  " + format_item(item, today))
    return 1  # non-zero so cron/scripts can alert


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", dest="file_global",
                        help="JSON data file (default: ~/.free-tier-tracker.json)")
    # --file is also accepted after the subcommand, e.g. `tracker.py list --file data.json`
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--file", dest="file_sub", default=None,
                        help="JSON data file (default: ~/.free-tier-tracker.json)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", parents=[common], help="track a service")
    p_add.add_argument("name")
    p_add.add_argument("--expires", required=True, help="expiry/renewal date, YYYY-MM-DD")
    p_add.add_argument("--cost-after", type=float, default=None,
                       help="monthly cost after the free period, in USD")
    p_add.add_argument("--note", default="", help="free-form note")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", parents=[common], help="list tracked services by expiry")
    p_list.set_defaults(func=cmd_list)

    p_check = sub.add_parser("check", parents=[common], help="warn about near-term expirations")
    p_check.add_argument("--days", type=int, default=7)
    p_check.set_defaults(func=cmd_check)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
