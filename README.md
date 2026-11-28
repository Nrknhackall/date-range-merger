# Date Range Merger

Merge overlapping inclusive date ranges from a CSV into a sorted, compact list. Consecutive ranges are merged by default; `--keep-adjacent` leaves them separate while still combining actual overlap. Output is CSV with inclusive day counts.

```csv
start,end
2026-04-01,2026-04-07
2026-04-05,2026-04-10
```

```powershell
python date_range_merger.py ranges.csv
```

Requires Python 3.10+ and the standard library only. Exit status is 0 on success and 2 for invalid dates or input.

Run tests with `python -m unittest discover -s tests -v`.
