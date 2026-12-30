import logging
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from youtube_downloader.cli import main
from youtube_downloader.config import load_settings
from youtube_downloader.controller import Controller
from youtube_downloader.diagnostics import Check
from youtube_downloader.exceptions import ConfigurationError


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve() / "Dữ liệu thử"
        self.config = self.home / "config.toml"
        self.app = Controller(self.home)

    def run_cli(self, command):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main([command, "--home", str(self.home)])
        return code, out.getvalue(), err.getvalue()

    def test_init_creates_workspace_and_log(self):
        handlers = list(logging.getLogger().handlers)
        code, output, error = self.run_cli("init")
        self.assertEqual((code, error), (0, ""))
        self.assertIn(str(self.home), output)
        self.assertTrue(self.config.is_file())
        self.assertTrue((self.home / "downloads").is_dir())
        log = self.home / "logs" / "app.log"
        self.assertIn("Workspace initialized", log.read_text(encoding="utf-8"))
        self.assertEqual(logging.getLogger().handlers, handlers)

    def test_init_preserves_modified_settings_and_media(self):
        self.app.initialize()
        contents = "download_dir = 'My files'\nlog_level = 'warning'\n"
        self.config.write_text(contents, encoding="utf-8")
        settings = self.app.initialize()
        self.assertEqual(settings.download_dir, self.home / "My files")
        self.assertEqual(settings.log_level, "WARNING")
        media = settings.download_dir / "sample.mp4"
        media.write_bytes(b"demo")
        self.app.initialize()
        self.assertEqual(media.read_bytes(), b"demo")
        self.assertEqual(self.config.read_text(encoding="utf-8"), contents)
        log = self.home / "logs" / "app.log"
        self.assertEqual(len(log.read_text(encoding="utf-8").splitlines()), 1)

    def test_absolute_download_path(self):
        self.home.mkdir()
        target = self.home.parent / "external"
        self.config.write_text(f"download_dir = '{target}'", encoding="utf-8")
        self.assertEqual(self.app.initialize().download_dir, target)
        self.assertTrue(target.is_dir())

    def test_invalid_settings_are_preserved(self):
        self.home.mkdir()
        for value in (b"bad =", b"\xff", b"download_dir = ' '", b"download_dir = 4",
                      b"log_level = 'LOUD'", b"log_level = []", b"format = 'mp4'"):
            with self.subTest(value=value):
                self.config.write_bytes(value)
                with self.assertRaises(ConfigurationError):
                    load_settings(self.home)
                self.assertEqual(self.run_cli("init")[0], 1)
                self.assertEqual(self.run_cli("doctor")[0], 1)
                self.assertEqual(self.config.read_bytes(), value)
                self.assertFalse((self.home / "logs").exists())

    def test_no_secret_echo_on_toml_error(self):
        self.home.mkdir()
        self.config.write_text("token = DEMO_SECRET", encoding="utf-8")
        code, out, err = self.run_cli("doctor")
        self.assertEqual(code, 1)
        self.assertNotIn("DEMO_SECRET", out + err)

    def test_doctor_uses_defaults_without_side_effects(self):
        checks = self.app.doctor()
        self.assertTrue(all(check.ok for check in checks if check.required))
        self.assertIn("SQLite", [check.name for check in checks])
        self.assertFalse(self.home.exists())

    @patch("youtube_downloader.diagnostics.which", return_value=None)
    @patch("youtube_downloader.diagnostics.find_spec", return_value=None)
    def test_missing_optional_dependencies(self, _spec, _which):
        code, out, err = self.run_cli("doctor")
        self.assertEqual((code, err), (0, ""))
        for name in ("yt-dlp", "ffmpeg", "ffprobe"):
            self.assertIn(f"[OPTIONAL] {name}", out)

    @patch("youtube_downloader.diagnostics.check_sqlite",
           return_value=Check("SQLite", False, "unavailable"))
    def test_missing_required_dependency(self, _check):
        code, out, _ = self.run_cli("doctor")
        self.assertEqual(code, 1)
        self.assertIn("[FAIL] SQLite", out)

    def test_path_collision_does_not_overwrite_file(self):
        self.home.mkdir()
        conflict = self.home / "downloads"
        conflict.write_bytes(b"keep")
        for command in ("init", "doctor"):
            self.assertEqual(self.run_cli(command)[0], 1)
        self.assertEqual(conflict.read_bytes(), b"keep")

    def test_module_entry_point(self):
        result = subprocess.run(
            [sys.executable, "-m", "youtube_downloader", "doctor", "--home", str(self.home)],
            capture_output=True, timeout=15,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(b"[OK] Python", result.stdout)
        self.assertFalse(self.home.exists())
