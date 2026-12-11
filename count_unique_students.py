#!/usr/bin/env python3
"""Count unique, non-empty student labels in a CSV file."""

import argparse
import csv
from pathlib import Path

def all_submissions_file_path(week, order, interactive):
  return f"{"non" if not interactive else ""}interactive/COS_226_F2026_Q{week}{order}{"I" if interactive else ""}_all_submissions.csv"


def count_unique_students(csv_path: Path) -> int:
    with csv_path.open(newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames is None:
            raise ValueError("The CSV file has no header row.")

        label_column = next(
            (name for name in reader.fieldnames if name.strip().lower() == "label"),
            None,
        )
        if label_column is None:
            raise ValueError("The CSV file does not contain a 'Label' column.")

        return len(
            {
                row[label_column].strip()
                for row in reader
                if row.get(label_column) and row[label_column].strip()
            }
        )

for week in range(2, 6):
  for order in ["A", "B"]:
    for interactive in [True, False]:
      print(count_unique_students(Path(all_submissions_file_path(week, order, interactive))))


# def main() -> None:
#     parser = argparse.ArgumentParser(
#         description="Print the number of unique students in a CSV Label column."
#     )
#     parser.add_argument("data_file", type=Path, help="Path to the CSV data file")
#     args = parser.parse_args()

#     try:
#         print(count_unique_students(args.data_file))
#     except (OSError, csv.Error, ValueError) as error:
#         parser.error(str(error))


# if __name__ == "__main__":
#     main()
