"""Offline checks. Optional dependencies are detected without executing them."""

import sys
from dataclasses import dataclass
from importlib.util import find_spec
from shutil import which

from .config import Settings


@dataclass(frozen=True, slots=True)
class Check:
    name: str
    ok: bool
    detail: str
    required: bool = True


def check_sqlite() -> Check:
    try:
        import sqlite3
    except ImportError:
        return Check("SQLite", False, "sqlite3 module unavailable")
    try:
        connection = sqlite3.connect(":memory:")
        try:
            connection.execute("SELECT 1").fetchone()
        finally:
            connection.close()
    except sqlite3.Error:
        return Check("SQLite", False, "in-memory query failed")
    return Check("SQLite", True, sqlite3.sqlite_version)


def diagnose(settings: Settings) -> list[Check]:
    source = settings.home / "config.toml"
    checks = [
        Check("Python", sys.version_info >= (3, 12), sys.version.split()[0]),
        check_sqlite(),
        Check("Configuration", True, str(source) if source.is_file() else "defaults"),
    ]
    for folder in (settings.home, settings.download_dir, settings.log_dir):
        if folder.exists() and not folder.is_dir():
            checks.append(Check("Directory", False, str(folder)))
    available = find_spec("yt_dlp") is not None
    checks.append(Check("yt-dlp", available, "installed" if available else "missing", False))
    for tool in ("ffmpeg", "ffprobe"):
        location = which(tool)
        checks.append(Check(tool, bool(location), location or "missing from PATH", False))
    return checks
