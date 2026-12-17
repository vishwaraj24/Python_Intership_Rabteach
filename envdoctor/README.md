# EnvDoctor — Python Environment Diagnostic CLI

A small, installable Python command-line application that checks the local development environment. It reports the Python runtime, disk capacity, configured environment-variable presence, developer tools on `PATH`, and configured Python module dependencies.

> Environment variable **values are never printed**. Only whether each configured variable is set is reported.

## Requirements

- Python 3.9+
- `pip`
- Optional: Git and a shell

## Create an isolated environment and install

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

The `pyproject.toml` defines the package and the `envdoctor` console entry point.

## Usage

Run the default human-readable report:

```bash
envdoctor
```

Use a JSON configuration file:

```bash
envdoctor --config config.example.json
```

Print structured JSON:

```bash
envdoctor --config config.example.json --format json
```

Save a report to a file:

```bash
envdoctor --config config.example.json --format json --output reports/environment.json
envdoctor --config config.example.json --output reports/environment.txt
```

Run without installing the console command:

```bash
python -m envdoctor.cli --config config.example.json --format json
```

## Configuration

Copy `config.example.json` and edit the lists:

- `required_modules`: import names checked with Python's import discovery.
- `tools`: executable names searched for on `PATH`.
- `environment_variables`: variable names checked for presence. Their values are not exposed.

All three properties are optional. If omitted, the built-in developer-tool list is used.

## Exit codes

| Code | Meaning |
|---:|---|
| `0` | All configured checks passed |
| `1` | A configured developer tool is missing |
| `2` | Configuration or report-output path error |
| `3` | One or more required Python modules are missing |

When both a required module and a tool are missing, code `3` takes precedence.

## Tests

```bash
python -m pytest -q
```

The test suite covers a passing environment, a missing Python dependency, a missing configuration path, and invalid configuration structure.

## Example reports

Sample outputs are in `reports/`. They are illustrative fixtures, not measurements of your computer.

## Project layout

```text
envdoctor/
├── pyproject.toml
├── README.md
├── config.example.json
├── src/
│   └── envdoctor/
│       ├── __init__.py
│       ├── core.py
│       └── cli.py
├── tests/
│   └── test_core.py
├── examples/
└── reports/
    ├── sample-report.txt
    └── sample-report.json
```

## Supplied internship data

The supplied `diagnostic-events.json` is preserved under `examples/` as provided. It is event-log sample data and is not consumed by this environment-inspection CLI.

## Notes

- The report's disk figures refer to the filesystem containing the current working directory.
- Developer-tool detection checks whether a command can be found on `PATH`; it does not validate tool versions.
- Python module checks use import names, which may differ from package names.
