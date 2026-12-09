import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any


def generate_summary(rows: list[dict[str, Any]], stats: dict[str, int]) -> dict[str, Any]:
    """Compute aggregate totals, category breakdowns, and top transactions."""
    amounts = [float(r["amount"]) for r in rows]
    total_amount = round(sum(amounts), 2)
    count = len(rows)
    avg_amount = round(total_amount / count, 2) if count else 0.0

    by_category: dict[str, float] = defaultdict(float)
    by_month: dict[str, float] = defaultdict(float)

    for r in rows:
        amt = float(r["amount"])
        by_category[r["category"]] = round(by_category[r["category"]] + amt, 2)
        month_key = r["date"][:7]
        by_month[month_key] = round(by_month[month_key] + amt, 2)

    sorted_categories = sorted(by_category.items(), key=lambda x: x[1], reverse=True)
    highest_row = max(rows, key=lambda r: float(r["amount"])) if rows else None

    return {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "pipeline_stats": stats,
        "total_records": count,
        "total_amount": total_amount,
        "average_amount": avg_amount,
        "highest_entry": highest_row,
        "by_category": dict(sorted_categories),
        "by_month": dict(sorted(by_month.items())),
    }


def write_reports(summary: dict[str, Any], output_dir: Path) -> tuple[Path, Path]:
    """Export human-readable Markdown summary and machine-readable JSON summary."""
    output_dir.mkdir(parents=True, exist_ok=True)
    md_path = output_dir / "summary_report.md"
    json_path = output_dir / "summary_report.json"

    json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    stats = summary["pipeline_stats"]
    lines = [
        "# Automated Data Summary Report",
        "",
        f"- **Generated:** {summary['generated_at']}",
        f"- **Rows Read:** {stats['rows_read']}",
        f"- **Valid Cleaned Records:** {summary['total_records']}",
        f"- **Invalid Rows Skipped:** {stats['rows_skipped_invalid']}",
        f"- **Duplicates Removed:** {stats['duplicates_removed']}",
        f"- **Total Amount:** {summary['total_amount']:.2f}",
        f"- **Average Entry Amount:** {summary['average_amount']:.2f}",
    ]

    if summary["highest_entry"]:
        top = summary["highest_entry"]
        lines.append(
            f"- **Highest Entry:** {top['amount']} ({top['category']} on {top['date']} — {top['description']})"
        )

    lines.extend(["", "## Breakdown by Category", ""])
    if summary["by_category"]:
        for cat, amt in summary["by_category"].items():
            lines.append(f"- **{cat}:** {amt:.2f}")
    else:
        lines.append("- No valid entries found.")

    lines.extend(["", "## Breakdown by Month", ""])
    if summary["by_month"]:
        for month, amt in summary["by_month"].items():
            lines.append(f"- **{month}:** {amt:.2f}")
    else:
        lines.append("- No monthly data available.")

    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return md_path, json_path