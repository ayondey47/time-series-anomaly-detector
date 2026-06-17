"""Command-line interface for the time-series anomaly detector.

Reads a CSV with a value column (and optional label column) and reports
anomalies.

Usage:
    python cli.py sample_data/daily_volume.csv --value-col volume --label-col date
    python cli.py series.csv --window 14 --threshold 2.5
"""

from __future__ import annotations

import argparse
import csv

from tsanomaly import detect_anomalies


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Detect spikes/drops in a time series via rolling z-score."
    )
    parser.add_argument("csv_path")
    parser.add_argument("--value-col", default="value")
    parser.add_argument("--label-col", default=None,
                        help="Optional column (e.g. date) used to label findings")
    parser.add_argument("--window", type=int, default=20)
    parser.add_argument("--threshold", type=float, default=3.0)
    args = parser.parse_args(argv)

    values: list[float] = []
    labels: list[str] = []
    try:
        with open(args.csv_path, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            if args.value_col not in (reader.fieldnames or []):
                print(f"Column '{args.value_col}' not found.")
                return 2
            for row in reader:
                cell = (row.get(args.value_col) or "").replace(",", "").strip()
                if cell == "":
                    continue
                values.append(float(cell))
                labels.append(row.get(args.label_col, "") if args.label_col else "")
    except FileNotFoundError:
        print(f"File not found: {args.csv_path}")
        return 2

    anomalies = detect_anomalies(values, args.window, args.threshold)
    if not anomalies:
        print(f"No anomalies in {len(values)} points "
              f"(window={args.window}, threshold={args.threshold}).")
        return 0

    print(f"Found {len(anomalies)} anomaly(ies) in {len(values)} points:\n")
    for a in anomalies:
        label = f" [{labels[a.index]}]" if args.label_col and labels[a.index] else ""
        print(str(a) + label)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
