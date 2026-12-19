from pathlib import Path
from report_automation.service import process_data, generate_report


def test_process_data_calculates_summary():
    result = process_data([
        {"id": 1, "userId": 4, "title": "  First  ", "body": "Body"},
        {"id": 2, "userId": 4, "title": "Second", "body": "Text"},
    ])
    assert result["total_records"] == 2
    assert result["unique_users"] == 1
    assert result["records"][0]["title"] == "First"
    assert result["records_per_user"]["4"] == 2


def test_generate_report_creates_artifacts(tmp_path: Path):
    summary = process_data([{"id": 1, "userId": 1, "title": "Demo", "body": "Example"}])
    paths = generate_report(summary, tmp_path)
    assert all(Path(path).exists() for path in paths.values())
