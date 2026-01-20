import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from app import config as app_config


class ResolveEnvTests(unittest.TestCase):
    def test_cli_env_wins_over_env_var(self) -> None:
        with patch.dict(os.environ, {"APP_ENV": "prod"}, clear=True):
            self.assertEqual(app_config.resolve_env("dev"), "dev")

    def test_env_var_used_when_cli_missing(self) -> None:
        with patch.dict(os.environ, {"APP_ENV": "prod"}, clear=True):
            self.assertEqual(app_config.resolve_env(None), "prod")

    def test_default_env_when_missing(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(app_config.resolve_env(None), "dev")

    def test_invalid_environment_raises(self) -> None:
        with self.assertRaises(ValueError):
            app_config.resolve_env("staging")


class LoadConfigTests(unittest.TestCase):
    def test_missing_file_uses_defaults(self) -> None:
        with TemporaryDirectory() as tmp:
            cfg = app_config.load_config("dev", base_dir=Path(tmp))
            defaults = app_config.DEFAULTS["dev"]
            self.assertEqual(cfg.api_base_url, defaults["api_base_url"])
            self.assertEqual(cfg.db_path, defaults["db_path"])
            self.assertEqual(cfg.timeout_seconds, defaults["timeout_seconds"])
            self.assertEqual(cfg.max_retries, defaults["max_retries"])

    def test_json_overrides_merge_defaults(self) -> None:
        with TemporaryDirectory() as tmp:
            cfg_path = Path(tmp) / "config_dev.json"
            with cfg_path.open("w", encoding="utf-8") as handle:
                json.dump({"api_base_url": "https://override.example.com/v1", "timeout_seconds": 7}, handle)

            cfg = app_config.load_config("dev", base_dir=Path(tmp))
            self.assertEqual(cfg.api_base_url, "https://override.example.com/v1")
            self.assertEqual(cfg.timeout_seconds, 7)
            self.assertEqual(cfg.max_retries, app_config.DEFAULTS["dev"]["max_retries"])

    def test_invalid_json_shape_raises(self) -> None:
        with TemporaryDirectory() as tmp:
            cfg_path = Path(tmp) / "config_dev.json"
            cfg_path.write_text("[]", encoding="utf-8")

            with self.assertRaises(ValueError):
                app_config.load_config("dev", base_dir=Path(tmp))

    def test_invalid_value_type_raises(self) -> None:
        with TemporaryDirectory() as tmp:
            cfg_path = Path(tmp) / "config_dev.json"
            cfg_path.write_text(json.dumps({"timeout_seconds": "slow"}), encoding="utf-8")

            with self.assertRaises(ValueError):
                app_config.load_config("dev", base_dir=Path(tmp))


if __name__ == "__main__":
    unittest.main()
