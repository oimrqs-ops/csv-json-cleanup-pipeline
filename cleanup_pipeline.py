from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path


REQUIRED_COLUMNS = ["name", "email", "status", "amount", "submitted_at"]
STATUS_MAP = {
    "done": "completed",
    "complete": "completed",
    "completed": "completed",
    "paid": "completed",
    "new": "pending",
    "open": "pending",
    "pending": "pending",
    "blocked": "blocked",
    "failed": "blocked",
}


@dataclass
class CleanupResult:
    clean_rows: list[dict]
    rejected_rows: list[dict]
    duplicate_count: int


def normalize_email(value: str) -> str:
    return (value or "").strip().lower()


def normalize_name(value: str) -> str:
    return " ".join((value or "").strip().split()).title()


def normalize_status(value: str) -> str:
    key = (value or "").strip().lower()
    return STATUS_MAP.get(key, key.replace(" ", "-") or "pending")


def parse_amount(value: str) -> str:
    raw = (value or "").strip().replace("$", "").replace(",", "")
    try:
      amount = Decimal(raw)
    except InvalidOperation as exc:
      raise ValueError("invalid amount") from exc
    if amount < 0:
      raise ValueError("negative amount")
    return str(amount.quantize(Decimal("0.01")))


def parse_date(value: str) -> str:
    raw = (value or "").strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y"):
      try:
        return datetime.strptime(raw, fmt).date().isoformat()
      except ValueError:
        continue
    raise ValueError("invalid date")


def validate_header(fieldnames: list[str] | None) -> None:
    missing = [column for column in REQUIRED_COLUMNS if column not in (fieldnames or [])]
    if missing:
      raise ValueError(f"missing required columns: {', '.join(missing)}")


def cleanup_rows(rows: list[dict]) -> CleanupResult:
    clean_rows = []
    rejected_rows = []
    seen_emails = set()
    duplicate_count = 0

    for index, row in enumerate(rows, start=2):
      email = normalize_email(row.get("email", ""))
      if not email:
        rejected_rows.append({**row, "row_number": index, "reject_reason": "missing email"})
        continue
      if email in seen_emails:
        duplicate_count += 1
        rejected_rows.append({**row, "row_number": index, "reject_reason": "duplicate email"})
        continue

      try:
        clean_row = {
          "name": normalize_name(row.get("name", "")),
          "email": email,
          "status": normalize_status(row.get("status", "")),
          "amount": parse_amount(row.get("amount", "")),
          "submitted_at": parse_date(row.get("submitted_at", "")),
        }
      except ValueError as exc:
        rejected_rows.append({**row, "row_number": index, "reject_reason": str(exc)})
        continue

      seen_emails.add(email)
      clean_rows.append(clean_row)

    return CleanupResult(clean_rows, rejected_rows, duplicate_count)


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
      reader = csv.DictReader(handle)
      validate_header(reader.fieldnames)
      return list(reader)


def write_rejects(path: Path, rows: list[dict]) -> None:
    fieldnames = REQUIRED_COLUMNS + ["row_number", "reject_reason"]
    with path.open("w", newline="", encoding="utf-8") as handle:
      writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
      writer.writeheader()
      writer.writerows(rows)


def write_report(path: Path, result: CleanupResult) -> None:
    report = f"""# Cleanup Report

## Summary

- Clean rows: {len(result.clean_rows)}
- Rejected rows: {len(result.rejected_rows)}
- Duplicate rows: {result.duplicate_count}

## Checks

- Required columns present: {', '.join(REQUIRED_COLUMNS)}
- Emails normalized to lowercase
- Names normalized to title case
- Dates normalized to ISO format
- Amounts normalized to 2 decimal places

## Handoff

Review `out/rejects.csv` before importing the cleaned JSON. Rejected rows are
kept visible so the source owner can correct data without losing context.
"""
    path.write_text(report, encoding="utf-8")


def run(input_path: Path, out_dir: Path) -> CleanupResult:
    rows = read_csv(input_path)
    result = cleanup_rows(rows)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "clean.json").write_text(json.dumps(result.clean_rows, indent=2), encoding="utf-8")
    write_rejects(out_dir / "rejects.csv", result.rejected_rows)
    write_report(out_dir / "cleanup-report.md", result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean and validate CSV exports.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args()

    result = run(args.input, args.out)
    print(f"clean={len(result.clean_rows)} rejected={len(result.rejected_rows)} duplicates={result.duplicate_count}")


if __name__ == "__main__":
    main()
