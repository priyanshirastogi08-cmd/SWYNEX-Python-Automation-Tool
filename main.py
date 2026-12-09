import argparse
import logging
import sys
from pathlib import Path

from cleaner import DataCleaningError, clean_records, write_cleaned_csv
from reporter import generate_summary, write_reports


def setup_logging(log_file: Path | None) -> None:
    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]
    if log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file, encoding="utf-8"))

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=handlers,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Automate CSV data cleaning and summary report generation."
    )
    parser.add_argument(
        "input_csv",
        type=Path,
        help="Path to the raw input CSV file (must include date, category, amount).",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Directory for cleaned CSV and generated reports (default: output/).",
    )
    parser.add_argument(
        "--log-file",
        type=Path,
        default=Path("output/automation.log"),
        help="Path to log file (default: output/automation.log).",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    setup_logging(args.log_file)

    try:
        rows, stats = clean_records(args.input_csv)
        cleaned_csv_path = args.output_dir / "cleaned_data.csv"
        write_cleaned_csv(rows, cleaned_csv_path)

        summary = generate_summary(rows, stats)
        md_path, json_path = write_reports(summary, args.output_dir)

        logging.info("Cleaned CSV saved to: %s", cleaned_csv_path)
        logging.info("Markdown report saved to: %s", md_path)
        logging.info("JSON report saved to: %s", json_path)
        return 0
    except DataCleaningError as exc:
        logging.error("Automation failed: %s", exc)
        return 1
    except Exception as exc:
        logging.exception("Unexpected error during automation: %s", exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())