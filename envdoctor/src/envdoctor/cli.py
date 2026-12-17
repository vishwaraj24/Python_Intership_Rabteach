"""Command-line interface for EnvDoctor."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import ConfigError, human_report, inspect_environment, load_config

EXIT_OK = 0
EXIT_CHECKS_FAILED = 1
EXIT_CONFIG_ERROR = 2
EXIT_MISSING_DEPENDENCY = 3


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="envdoctor",
        description="Inspect Python, disk space, environment variables, and developer tools.",
    )
    parser.add_argument("--config", help="Path to a JSON configuration file.")
    parser.add_argument("--format", choices=("text", "json"), default="text",
                        help="Output format (default: text).")
    parser.add_argument("--output", help="Write the report to this file instead of stdout.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        config = load_config(args.config)
    except ConfigError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return EXIT_CONFIG_ERROR

    report = inspect_environment(config)
    rendered = (json.dumps(report, indent=2) if args.format == "json"
                else human_report(report))

    if args.output:
        try:
            Path(args.output).expanduser().write_text(rendered + "\n", encoding="utf-8")
        except OSError as exc:
            print(f"Could not write report: {exc}", file=sys.stderr)
            return EXIT_CONFIG_ERROR
    else:
        print(rendered)

    if report["summary"]["missing_modules"]:
        return EXIT_MISSING_DEPENDENCY
    if not report["summary"]["ok"]:
        return EXIT_CHECKS_FAILED
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
