"""Offline command line interface for workspace setup and diagnostics."""

import argparse
import sys
from pathlib import Path

from .controller import Controller
from .exceptions import DownloaderError


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="youtube-downloader")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, description in (
        ("init", "Create local settings, downloads and logs without overwriting settings"),
        ("doctor", "Check the offline environment without creating runtime files"),
    ):
        command = commands.add_parser(name, help=description)
        command.add_argument(
            "--home", type=Path, default=Path(".youtube-downloader"),
            help="Application directory (default: .youtube-downloader in current directory)",
        )
    args = parser.parse_args(argv)
    controller = Controller(args.home)
    try:
        if args.command == "init":
            settings = controller.initialize()
            print(f"Configuration: {settings.home / 'config.toml'}")
            print(f"Downloads: {settings.download_dir}")
            print(f"Logs: {settings.log_dir}")
            return 0
        checks = controller.doctor()
    except (DownloaderError, OSError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    for check in checks:
        label = "OK" if check.ok else "FAIL" if check.required else "OPTIONAL"
        print(f"[{label}] {check.name}: {check.detail}")
    return int(any(check.required and not check.ok for check in checks))
