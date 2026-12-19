"""Data ingestion, processing, and PDF report generation."""
import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image

from .config import API_URL, OUTPUT_DIR, REQUEST_TIMEOUT


def fetch_data(api_url: str = API_URL) -> list[dict[str, Any]]:
    """Fetch JSON data from an API endpoint."""
    response = requests.get(api_url, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    payload = response.json()
    if isinstance(payload, dict):
        payload = payload.get("data", [payload])
    if not isinstance(payload, list):
        raise ValueError("Expected a JSON array or an object containing a 'data' array.")
    return [row for row in payload if isinstance(row, dict)]


def process_data(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Clean records and calculate useful summary metrics."""
    cleaned = []
    for row in rows:
        title = str(row.get("title", row.get("name", "Untitled"))).strip()
        body = str(row.get("body", row.get("description", ""))).strip()
        cleaned.append({
            "id": row.get("id"),
            "user_id": row.get("userId", row.get("user_id")),
            "title": title,
            "body": body,
            "title_length": len(title),
        })

    user_counts = Counter(str(r["user_id"]) for r in cleaned if r["user_id"] is not None)
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_records": len(cleaned),
        "unique_users": len(user_counts),
        "records": cleaned,
        "records_per_user": dict(user_counts),
    }


def _make_chart(summary: dict[str, Any], path: Path) -> None:
    counts = summary["records_per_user"]
    fig, ax = plt.subplots(figsize=(7, 3.5))
    if counts:
        labels = list(counts.keys())[:12]
        values = [counts[k] for k in labels]
        ax.bar(labels, values)
        ax.set_xlabel("User ID")
        ax.set_ylabel("Number of records")
        ax.set_title("Records by user (first 12 users)")
    else:
        ax.text(0.5, 0.5, "No user ID data available", ha="center", va="center")
        ax.set_axis_off()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def generate_report(summary: dict[str, Any], output_dir: Path = OUTPUT_DIR) -> dict[str, str]:
    """Write JSON, CSV, chart PNG, and a formatted PDF report."""
    output_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = output_dir / f"report_{stamp}.json"
    csv_path = output_dir / f"report_{stamp}.csv"
    chart_path = output_dir / f"chart_{stamp}.png"
    pdf_path = output_dir / f"report_{stamp}.pdf"

    json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        fields = ["id", "user_id", "title", "body", "title_length"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(summary["records"])

    _make_chart(summary, chart_path)

    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(pdf_path), pagesize=A4)
    story = [
        Paragraph("Automated Data Report", styles["Title"]),
        Paragraph(f"Generated: {summary['generated_at']}", styles["Normal"]),
        Spacer(1, 14),
        Paragraph("Executive Summary", styles["Heading2"]),
        Paragraph(f"Total records: {summary['total_records']}", styles["BodyText"]),
        Paragraph(f"Unique users: {summary['unique_users']}", styles["BodyText"]),
        Spacer(1, 12),
        Paragraph("Records by User", styles["Heading2"]),
        Image(str(chart_path), width=460, height=230),
        Spacer(1, 12),
        Paragraph("Sample Records", styles["Heading2"]),
    ]
    table_data = [["ID", "User", "Title"]]
    for record in summary["records"][:12]:
        table_data.append([
            str(record["id"] or ""),
            str(record["user_id"] or ""),
            record["title"][:65],
        ])
    table = Table(table_data, colWidths=[55, 55, 360], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B53")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F0F4F8")]),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(table)
    doc.build(story)

    return {"pdf": str(pdf_path), "json": str(json_path),
            "csv": str(csv_path), "chart": str(chart_path)}


def run_report(api_url: str = API_URL, output_dir: Path = OUTPUT_DIR) -> dict[str, Any]:
    raw = fetch_data(api_url)
    summary = process_data(raw)
    files = generate_report(summary, output_dir)
    return {"status": "success", "records": summary["total_records"], "files": files}
