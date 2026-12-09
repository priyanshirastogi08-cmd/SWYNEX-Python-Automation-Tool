import csv
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class DataCleaningError(Exception):
    """Raised when an input CSV cannot be read or lacks required columns."""


def parse_amount(raw_value: str) -> float | None:
    """Parse currency strings like '$1,250.50', '-40', or 'N/A' into a valid float."""
    if raw_value is None:
        return None
    cleaned = raw_value.strip().replace("$", "").replace(",", "")
    if not cleaned or cleaned.lower() in {"na", "n/a", "null", "none", "-"}:
        return None
    try:
        value = float(cleaned)
    except ValueError:
        return None
    if value < 0:
        return None
    return round(value, 2)


def normalize_date(raw_date: str) -> str | None:
    """Normalize common date formats to YYYY-MM-DD."""
    if not raw_date:
        return None
    text = raw_date.strip()
    formats = ("%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d")
    for fmt in formats:
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def clean_records(input_path: Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Read a CSV file, clean & validate rows, remove duplicates, and return stats."""
    if not input_path.exists() or not input_path.is_file():
        raise DataCleaningError(f"Input file not found: {input_path}")

    required_columns = {"date", "category", "amount"}
    stats = {
        "rows_read": 0,
        "rows_cleaned": 0,
        "rows_skipped_invalid": 0,
        "duplicates_removed": 0,
    }
    cleaned_rows: list[dict[str, Any]] = []
    seen_keys: set[tuple[str, str, float, str]] = set()

    try:
        with input_path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames:
                raise DataCleaningError("CSV file has no header row.")

            normalized_headers = {h.strip().lower(): h for h in reader.fieldnames if h}
            missing = required_columns - set(normalized_headers.keys())
            if missing:
                raise DataCleaningError(f"Missing required CSV columns: {sorted(missing)}")

            for row in reader:
                stats["rows_read"] += 1
                raw_date = row.get(normalized_headers["date"], "")
                raw_cat = row.get(normalized_headers["category"], "")
                raw_amt = row.get(normalized_headers["amount"], "")
                raw_desc = (
                    row.get(normalized_headers["description"], "")
                    if "description" in normalized_headers
                    else ""
                )

                norm_date = normalize_date(raw_date or "")
                norm_cat = (raw_cat or "").strip().title()
                norm_amt = parse_amount(raw_amt or "")
                norm_desc = " ".join((raw_desc or "").strip().split())

                if not norm_date or not norm_cat or norm_amt is None:
                    stats["rows_skipped_invalid"] += 1
                    logger.warning(
                        "Row %d skipped due to invalid data: date=%r, category=%r, amount=%r",
                        stats["rows_read"] + 1,
                        raw_date,
                        raw_cat,
                        raw_amt,
                    )
                    continue

                dedup_key = (norm_date, norm_cat, norm_amt, norm_desc.lower())
                if dedup_key in seen_keys:
                    stats["duplicates_removed"] += 1
                    logger.info("Duplicate row skipped at line %d.", stats["rows_read"] + 1)
                    continue

                seen_keys.add(dedup_key)
                cleaned_rows.append(
                    {
                        "date": norm_date,
                        "category": norm_cat,
                        "amount": f"{norm_amt:.2f}",
                        "description": norm_desc or "General",
                    }
                )
                stats["rows_cleaned"] += 1

    except csv.Error as exc:
        raise DataCleaningError(f"Malformed CSV format: {exc}") from exc
    except OSError as exc:
        raise DataCleaningError(f"Failed reading CSV file: {exc}") from exc

    cleaned_rows.sort(key=lambda r: (r["date"], r["category"]))
    return cleaned_rows, stats


def write_cleaned_csv(rows: list[dict[str, Any]], output_path: Path) -> None:
    """Write cleaned records to a CSV file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["date", "category", "amount", "description"]
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)