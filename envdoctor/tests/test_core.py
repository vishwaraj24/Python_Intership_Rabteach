import json

from envdoctor.core import ConfigError, inspect_environment, load_config


def test_success_report_has_expected_sections(tmp_path, monkeypatch):
    config_file = tmp_path / "config.json"
    config_file.write_text(json.dumps({
        "required_modules": ["json"],
        "tools": ["python"],
        "environment_variables": ["PATH"],
    }))
    report = inspect_environment(load_config(config_file))
    assert report["python"]["version"]
    assert report["disk"]["total_bytes"] > 0
    assert report["required_modules"] == [{"name": "json", "available": True}]
    assert report["developer_tools"][0]["path"]
    assert report["environment_variables"][0]["is_set"] is True
    assert report["summary"]["ok"] is True


def test_missing_dependency_is_reported(tmp_path):
    config_file = tmp_path / "missing.json"
    config_file.write_text(json.dumps({
        "required_modules": ["module_that_should_not_exist_envdoctor"],
        "tools": [],
        "environment_variables": [],
    }))
    report = inspect_environment(load_config(config_file))
    assert report["summary"]["ok"] is False
    assert "module_that_should_not_exist_envdoctor" in report["summary"]["missing_modules"]


def test_malformed_configuration_path_raises_config_error(tmp_path):
    missing_path = tmp_path / "does-not-exist.json"
    try:
        load_config(missing_path)
    except ConfigError as exc:
        assert "does not exist" in str(exc)
    else:
        raise AssertionError("Expected ConfigError for missing configuration path")


def test_invalid_configuration_shape_is_rejected(tmp_path):
    config_file = tmp_path / "bad.json"
    config_file.write_text('{"required_modules": "not-a-list"}')
    try:
        load_config(config_file)
    except ConfigError as exc:
        assert "list of non-empty strings" in str(exc)
    else:
        raise AssertionError("Expected ConfigError for invalid configuration")
