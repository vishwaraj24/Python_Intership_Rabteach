# Enterprise Python Automation Capstone
## Automated API-Powered PDF Report Generator

A packaged Python application that fetches data from a REST API, processes it, generates PDF/CSV/JSON reports with a chart, and can run automatically on a schedule. It includes a CLI and a FastAPI backend.

> Default data source: JSONPlaceholder, a public demo API. Replace it with an authorized business API for a real deployment.

## Capstone requirements covered

- **Backend API integration:** `requests` fetches JSON from a configurable REST endpoint; FastAPI exposes report-generation endpoints.
- **Data processing:** cleans fields and calculates record counts, unique users, and per-user totals.
- **Automated scheduling:** APScheduler runs report generation at a configurable interval.
- **Packaging:** `pyproject.toml` defines dependencies and installs the `reportbot` command.
- **CLI:** `argparse` supports one-time runs, scheduling, and serving the API.
- **Documentation:** architecture, installation, commands, and examples are documented below.

## Architecture

```mermaid
flowchart TD
    A[External REST API] --> B[HTTP ingestion - requests]
    B --> C[Validation and data cleaning]
    C --> D[Summary metrics]
    D --> E[PDF report - ReportLab]
    D --> F[CSV and JSON exports]
    D --> G[Chart - Matplotlib]
    H[CLI - argparse] --> I[Application service]
    J[FastAPI backend] --> I
    K[APScheduler] --> I
    I --> B
```

## Project structure

```text
Enterprise_Python_Automation_Capstone/
├── src/report_automation/
│   ├── __init__.py
│   ├── api.py
│   ├── cli.py
│   ├── config.py
│   ├── scheduler.py
│   └── service.py
├── tests/
│   └── test_service.py
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## Requirements

- Python 3.9+
- Internet access to call the configured API

## Installation

Create and activate a virtual environment.

**Windows PowerShell**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
```

**macOS/Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

Install test dependencies:
```bash
python -m pip install -e ".[dev]"
```

## CLI usage

Generate a report once:
```bash
reportbot run
```

Use another JSON API:
```bash
reportbot run --api-url https://jsonplaceholder.typicode.com/posts
```

Schedule a report every 30 minutes:
```bash
reportbot schedule --minutes 30
```
Stop the scheduler with `Ctrl+C`.

Start the backend API:
```bash
reportbot serve
```
Then open `http://127.0.0.1:8000/docs`.

## REST API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/reports/run` | Fetch data and generate a report |

Example body for `POST /reports/run`:
```json
{
  "api_url": "https://jsonplaceholder.typicode.com/posts"
}
```

## Output

The `reports/` folder is created automatically and contains timestamped:
- PDF report with summary metrics, chart, and sample records
- JSON processed data
- CSV processed data
- PNG chart used in the PDF

## Configuration

Set optional environment variables in PowerShell:
```powershell
$env:REPORT_API_URL="https://jsonplaceholder.typicode.com/posts"
$env:REPORT_OUTPUT_DIR="reports"
$env:REPORT_REQUEST_TIMEOUT="20"
```

## Tests

```bash
pytest -v
```

## Production-readiness notes

This is a capstone starter implementation, not a fully hardened enterprise deployment. Before production use, add API authentication, retry/backoff, structured logs, persistent job state, monitoring/alerting, access controls, and deployment secrets management. Use only APIs you are authorized to access and validate external data before relying on it.

## Mentor review checklist

- [ ] Install the package successfully with `python -m pip install -e .`
- [ ] Run `reportbot run` and verify PDF, CSV, JSON, and PNG files are created.
- [ ] Start `reportbot serve` and test `/health` and `/reports/run` in Swagger.
- [ ] Run `reportbot schedule --minutes 1` and confirm scheduled output.
- [ ] Run `pytest -v`.
- [ ] Add screenshots of successful execution and push the complete project to GitHub.

## License

MIT
