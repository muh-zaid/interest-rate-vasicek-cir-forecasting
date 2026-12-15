"""Download the FRED DGS10 series into data/DGS10.csv.

DGS10 is the market yield on US Treasury securities at 10-year constant
maturity (percent per annum, daily), sourced from the Board of Governors
of the Federal Reserve System (H.15) via FRED, Federal Reserve Bank of
St. Louis: https://fred.stlouisfed.org/series/DGS10

Uses FRED's public CSV endpoint; no API key is required. The default
window (2007-03-06 to 2024-09-05) matches the sample behind the stored
notebook results. Widening the window changes the sample and the numbers.

Output schema: DATE,IR with dates as M/D/YY and "." for missing values,
matching the file the notebook was originally run with.
"""

import argparse
import csv
import io
import sys
import urllib.request
from datetime import date
from pathlib import Path

FRED_CSV_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10&cosd={start}&coed={end}"


def fetch(start: str, end: str) -> str:
    url = FRED_CSV_URL.format(start=start, end=end)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode("utf-8")


def convert(fred_csv_text: str) -> list[tuple[str, str]]:
    """Convert FRED's observation_date,DGS10 layout to DATE,IR rows."""
    rows = []
    reader = csv.DictReader(io.StringIO(fred_csv_text))
    date_field = "observation_date" if "observation_date" in (reader.fieldnames or []) else "DATE"
    for record in reader:
        raw_date = (record.get(date_field) or "").strip()
        value = (record.get("DGS10") or "").strip()
        if not raw_date:
            continue
        year, month, day = (int(part) for part in raw_date.split("-"))
        rows.append((f"{month}/{day}/{year % 100:02d}", value if value else "."))
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", default="2007-03-06", help="first date, YYYY-MM-DD")
    parser.add_argument("--end", default="2024-09-05", help="last date, YYYY-MM-DD")
    parser.add_argument(
        "--output",
        default=str(Path(__file__).resolve().parent.parent / "data" / "DGS10.csv"),
        help="where to write the CSV (default: data/DGS10.csv in the repo root)",
    )
    args = parser.parse_args()

    for label, value in (("--start", args.start), ("--end", args.end)):
        try:
            date.fromisoformat(value)
        except ValueError:
            parser.error(f"{label} must be YYYY-MM-DD, got {value!r}")

    rows = convert(fetch(args.start, args.end))
    if not rows:
        print("No rows returned from FRED; check the date window.", file=sys.stderr)
        return 1

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["DATE", "IR"])
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows ({rows[0][0]} to {rows[-1][0]}) to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
