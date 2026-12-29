#!/usr/bin/env python3
"""tally — a one-file expense ledger.

    tally add 250 food "lunch"
    tally add 60 travel
    tally list
    tally report
    tally report --month 2026-12

Everything goes in ~/.tally.csv (or TALLY_FILE), one line per entry.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import os
import sys
from collections import defaultdict
from pathlib import Path

FIELDS = ["date", "amount", "category", "note"]


def store() -> Path:
    return Path(os.environ.get("TALLY_FILE", Path.home() / ".tally.csv"))


def load() -> list[dict]:
    p = store()
    if not p.exists():
        return []
    with p.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save(rows: list[dict]) -> None:
    p = store()
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)


def money(n: float) -> str:
    return f"{n:,.2f}"


def cmd_add(a: argparse.Namespace) -> None:
    try:
        amount = float(a.amount)
    except ValueError:
        sys.exit(f"tally: '{a.amount}' is not a number")
    if amount <= 0:
        sys.exit("tally: amount has to be more than zero")

    rows = load()
    rows.append({
        "date": a.date or dt.date.today().isoformat(),
        "amount": f"{amount:.2f}",
        "category": a.category.strip().lower(),
        "note": a.note or "",
    })
    save(rows)
    print(f"added {money(amount)} to {a.category}")


def cmd_list(a: argparse.Namespace) -> None:
    rows = load()
    if a.month:
        rows = [r for r in rows if r["date"].startswith(a.month)]
    rows = rows[-a.last:]
    if not rows:
        print("no entries")
        return
    for r in rows:
        note = f"  {r['note']}" if r["note"] else ""
        print(f"  {r['date']}  {money(float(r['amount'])):>10}  {r['category']:<12}{note}")


def cmd_report(a: argparse.Namespace) -> None:
    rows = load()
    if a.month:
        rows = [r for r in rows if r["date"].startswith(a.month)]
    if not rows:
        print("no entries")
        return

    by_cat: dict[str, float] = defaultdict(float)
    for r in rows:
        by_cat[r["category"]] += float(r["amount"])

    total = sum(by_cat.values())
    width = max(len(c) for c in by_cat)

    print(f"\n  {'category':<{width}}  {'amount':>12}  {'share':>6}")
    print(f"  {'-' * width}  {'-' * 12}  {'-' * 6}")
    for cat, amt in sorted(by_cat.items(), key=lambda kv: -kv[1]):
        bar = "█" * max(1, round(amt / total * 20))
        print(f"  {cat:<{width}}  {money(amt):>12}  {amt / total * 100:5.1f}%  {bar}")
    print(f"  {'-' * width}  {'-' * 12}  {'-' * 6}")
    print(f"  {'total':<{width}}  {money(total):>12}\n")


def main() -> None:
    p = argparse.ArgumentParser(prog="tally", description="a one-file expense ledger")
    sub = p.add_subparsers(dest="cmd", required=True)

    q = sub.add_parser("add", help="add an expense")
    q.add_argument("amount")
    q.add_argument("category")
    q.add_argument("note", nargs="?", default="")
    q.add_argument("--date", help="YYYY-MM-DD (default: today)")
    q.set_defaults(func=cmd_add)

    q = sub.add_parser("list", help="show entries")
    q.add_argument("--month", help="YYYY-MM")
    q.add_argument("--last", type=int, default=20)
    q.set_defaults(func=cmd_list)

    q = sub.add_parser("report", help="totals by category")
    q.add_argument("--month", help="YYYY-MM")
    q.set_defaults(func=cmd_report)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
