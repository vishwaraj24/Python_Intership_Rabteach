"""Environment inspection logic. Safe by default: environment variable values are never printed."""
from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path
from typing import Any

DEFAULT_TOOLS = ["git", "pip", "pytest", "code", "docker", "node", "npm"]


class ConfigError(ValueError):
    """Raised when a configuration file is missing or malformed."""


def load_config(config_path: str | Path | None) -> dict[str, Any]:
    if config_path is None:
        return {"required_modules": [], "tools": DEFAULT_TOOLS, "environment_variables": []}

    path = Path(config_path).expanduser()
    if not path.exists():
        raise ConfigError(f"Configuration file does not exist: {path}")
    if not path.is_file():
        raise ConfigError(f"Configuration path is not a file: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ConfigError(f"Could not read valid JSON configuration: {exc}") from exc

    if not isinstance(data, dict):
        raise ConfigError("Configuration root must be a JSON object.")

    required_keys = {"required_modules", "tools", "environment_variables"}
    for key in required_keys:
        if key in data and (not isinstance(data[key], list) or
                            not all(isinstance(item, str) and item.strip() for item in data[key])):
            raise ConfigError(f"'{key}' must be a list of non-empty strings.")

    return {
        "required_modules": data.get("required_modules", []),
        "tools": data.get("tools", DEFAULT_TOOLS),
        "environment_variables": data.get("environment_variables", []),
    }


def inspect_environment(config: dict[str, Any]) -> dict[str, Any]:
    import os

    disk = shutil.disk_usage(Path.cwd())
    modules = []
    for name in config["required_modules"]:
        modules.append({
            "name": name,
            "available": importlib.util.find_spec(name) is not None,
        })

    tools = []
    for name in config["tools"]:
        tools.append({"name": name, "path": shutil.which(name)})

    env_vars = []
    for name in config["environment_variables"]:
        env_vars.append({"name": name, "is_set": bool(os.environ.get(name))})

    missing_modules = [item["name"] for item in modules if not item["available"]]
    missing_tools = [item["name"] for item in tools if item["path"] is None]

    return {
        "python": {
            "version": sys.version.split()[0],
            "implementation": sys.implementation.name,
            "executable": sys.executable,
        },
        "disk": {
            "location": str(Path.cwd()),
            "total_bytes": disk.total,
            "used_bytes": disk.used,
            "free_bytes": disk.free,
            "free_percent": round((disk.free / disk.total) * 100, 2) if disk.total else 0,
        },
        "environment_variables": env_vars,
        "developer_tools": tools,
        "required_modules": modules,
        "summary": {
            "missing_modules": missing_modules,
            "missing_tools": missing_tools,
            "ok": not missing_modules and not missing_tools,
        },
    }


def human_report(report: dict[str, Any]) -> str:
    py = report["python"]
    disk = report["disk"]
    lines = [
        "ENVDOCTOR — DEVELOPMENT ENVIRONMENT REPORT",
        "=" * 46,
        f"Python       : {py['version']} ({py['implementation']})",
        f"Executable   : {py['executable']}",
        f"Disk location: {disk['location']}",
        f"Disk free    : {disk['free_bytes']:,} bytes ({disk['free_percent']}%)",
        "",
        "Developer tools:",
    ]
    for item in report["developer_tools"]:
        lines.append(f"  {'FOUND' if item['path'] else 'MISSING'}  {item['name']}"
                     + (f" — {item['path']}" if item["path"] else ""))
    lines.append("")
    lines.append("Required Python modules:")
    if report["required_modules"]:
        for item in report["required_modules"]:
            lines.append(f"  {'FOUND' if item['available'] else 'MISSING'}  {item['name']}")
    else:
        lines.append("  No required modules configured.")
    lines.append("")
    lines.append("Configured environment variables (values hidden):")
    if report["environment_variables"]:
        for item in report["environment_variables"]:
            lines.append(f"  {'SET' if item['is_set'] else 'NOT SET'}  {item['name']}")
    else:
        lines.append("  None configured.")
    lines.append("")
    status = "PASS" if report["summary"]["ok"] else "CHECK REQUIRED"
    lines.append(f"Overall status: {status}")
    if report["summary"]["missing_modules"]:
        lines.append("Missing modules: " + ", ".join(report["summary"]["missing_modules"]))
    if report["summary"]["missing_tools"]:
        lines.append("Missing tools: " + ", ".join(report["summary"]["missing_tools"]))
    return "\n".join(lines)
