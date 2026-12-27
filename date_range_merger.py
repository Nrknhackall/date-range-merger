"""Merge overlapping inclusive ISO date ranges from a CSV file."""
from __future__ import annotations

import argparse
import csv
import re
import sys
from datetime import date, timedelta
from io import StringIO
from pathlib import Path
from typing import TextIO

DateRange = tuple[date, date]


def merge_ranges(ranges: list[DateRange], merge_adjacent: bool = True) -> list[DateRange]:
    for start, end in ranges:
        if end < start:
            raise ValueError(f"range end {end} is earlier than start {start}")
    merged: list[list[date]] = []
    for start, end in sorted(ranges):
        if not merged:
            merged.append([start, end])
            continue
        previous = merged[-1]
        overlaps = start <= previous[1]
        is_adjacent = merge_adjacent and previous[1] < date.max and start == previous[1] + timedelta(days=1)
        if overlaps or is_adjacent:
            previous[1] = max(previous[1], end)
        else:
            merged.append([start, end])
    return [(start, end) for start, end in merged]


def read_ranges(source: TextIO) -> list[DateRange]:
    reader = csv.reader(source, strict=True)
    ranges: list[DateRange] = []
    for line_number, row in enumerate(reader, 1):
        if not row or all(not cell.strip() for cell in row):
            continue
        if line_number == 1 and [cell.strip().lower() for cell in row] == ["start", "end"]:
            continue
        if len(row) != 2:
            raise ValueError(f"line {line_number}: expected start,end columns")
        try:
            start_text, end_text = row[0].strip(), row[1].strip()
            if not all(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value) for value in (start_text, end_text)):
                raise ValueError
            start, end = date.fromisoformat(start_text), date.fromisoformat(end_text)
        except ValueError as exc:
            raise ValueError(f"line {line_number}: dates must use YYYY-MM-DD") from exc
        if end < start:
            raise ValueError(f"line {line_number}: end date is earlier than start date")
        ranges.append((start, end))
    return ranges


def render_csv(ranges: list[DateRange]) -> str:
    output = StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("start", "end", "inclusive_days"))
    for start, end in ranges:
        writer.writerow((start.isoformat(), end.isoformat(), (end - start).days + 1))
    return output.getvalue()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Merge overlapping date ranges from CSV")
    parser.add_argument("csv_file", type=Path, help="two columns: start,end in YYYY-MM-DD; optional header")
    parser.add_argument("--keep-adjacent", action="store_true", help="merge overlaps only, leave consecutive dates separate")
    args = parser.parse_args(argv)
    try:
        with args.csv_file.open("r", encoding="utf-8-sig", newline="") as source:
            ranges = read_ranges(source)
        merged = merge_ranges(ranges, merge_adjacent=not args.keep_adjacent)
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    sys.stdout.write(render_csv(merged))
    print(f"# merged {len(ranges)} ranges into {len(merged)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
