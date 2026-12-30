"""Local settings. Relative paths are resolved against the application home."""

import tomllib
from dataclasses import dataclass
from pathlib import Path

from .exceptions import ConfigurationError

_DEFAULTS = 'download_dir = "downloads"\nlog_level = "INFO"\n'
_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}


@dataclass(frozen=True, slots=True)
class Settings:
    home: Path
    download_dir: Path
    log_level: str

    @property
    def log_dir(self) -> Path:
        return self.home / "logs"


def load_settings(home: Path) -> Settings:
    home = home.expanduser().resolve()
    path = home / "config.toml"
    defaults = tomllib.loads(_DEFAULTS)
    try:
        with path.open("rb") as stream:
            data = tomllib.load(stream)
    except FileNotFoundError:
        data = {}
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
        raise ConfigurationError("config.toml must be valid UTF-8 TOML.") from exc

    if data.keys() - defaults.keys():
        raise ConfigurationError("Only download_dir and log_level are supported.")
    values = defaults | data
    folder = values["download_dir"]
    level = values["log_level"]
    if not isinstance(folder, str) or not folder.strip() or "\x00" in folder:
        raise ConfigurationError("download_dir must be a non-empty directory path.")
    if not isinstance(level, str) or level.upper() not in _LEVELS:
        raise ConfigurationError("Invalid log_level in config.toml.")
    try:
        target = (home / Path(folder).expanduser()).resolve()
    except (RuntimeError, ValueError) as exc:
        raise ConfigurationError("Cannot resolve download_dir.") from exc
    return Settings(home, target, level.upper())


def initialize(home: Path) -> Settings:
    home = home.expanduser().resolve()
    home.mkdir(parents=True, exist_ok=True)
    try:
        with (home / "config.toml").open("x", encoding="utf-8") as stream:
            stream.write(_DEFAULTS)
    except FileExistsError:
        pass  # Never replace a user's edits.
    settings = load_settings(home)
    for folder in (settings.log_dir, settings.download_dir):
        folder.mkdir(parents=True, exist_ok=True)
    return settings
