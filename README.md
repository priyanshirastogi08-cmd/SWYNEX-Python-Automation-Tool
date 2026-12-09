# CSV Data Cleaner & Summary Report Generator

An automated Python command-line tool that cleans raw CSV datasets, normalizes dates and currency values, removes invalid or duplicate rows, and generates Markdown and JSON summary reports.

---

## Features

- **Automated Data Cleaning:** Standardizes dates to `YYYY-MM-DD`, strips currency symbols/commas, trims whitespace, and filters out negative or malformed entries.
- **Deduplication:** Removes exact duplicate records while tracking skipped and duplicate counts.
- **Report Generation:** Automatically exports `cleaned_data.csv`, `summary_report.md`, and `summary_report.json` with category and monthly breakdowns.
- **Error Handling & Logging:** Validates input files and headers gracefully and writes execution logs to console and file.

---

## Project Structure

```text
SWYNEX-Python-Automation-Tool/
├── main.py              # CLI entry point and pipeline runner
├── cleaner.py           # CSV parsing, validation, normalization, and deduplication
├── reporter.py          # Summary calculation and Markdown/JSON report export
├── data/
│   └── sample_expenses.csv
└── README.md
```
---

## Author

**Priyanshi Rastogi**  
B.Tech in Computer Science and Engineering, IIIT Pune  
- GitHub: [@priyanshirastogi08-cmd](https://github.com/priyanshirastogi08-cmd)
