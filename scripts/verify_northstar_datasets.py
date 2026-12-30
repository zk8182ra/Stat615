"""Verify CSV structure and record limits for the Northstar instructional datasets."""

import csv
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[1] / "datasets"
MAX_ROWS = 100_000


def main() -> None:
    datasets = sorted(DATA_DIR.glob("module_*.csv"))
    if len(datasets) != 18:
        raise RuntimeError(f"Expected 18 module files; found {len(datasets)}.")

    for path in datasets:
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.reader(handle)
            header = next(reader, None)
            if not header:
                raise RuntimeError(f"{path.name} has no header row.")
            rows = 0
            for row in reader:
                rows += 1
                if len(row) != len(header):
                    raise RuntimeError(
                        f"{path.name} row {rows + 1} has {len(row)} fields; expected {len(header)}."
                    )
            if rows == 0 or rows > MAX_ROWS:
                raise RuntimeError(f"{path.name} has invalid row count: {rows:,}.")
            print(f"{path.name}: {rows:,} rows, {len(header)} columns")


if __name__ == "__main__":
    main()
