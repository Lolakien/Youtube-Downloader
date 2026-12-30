"""The CLI and future desktop app share this entry point."""

from dataclasses import dataclass
from pathlib import Path

from .config import Settings, initialize, load_settings
from .diagnostics import Check, diagnose
from .logging_setup import application_log
from .models import DownloadPlan, Output, Status, VideoRequest


@dataclass(frozen=True, slots=True)
class Controller:
    home: Path

    def initialize(self) -> Settings:
        settings = initialize(self.home)
        with application_log(settings) as logger:
            logger.info("Workspace initialized")
        return settings

    def doctor(self) -> list[Check]:
        return diagnose(load_settings(self.home))

    @staticmethod
    def plan(
        request: VideoRequest,
        *,
        verified: frozenset[Output] = frozenset(),
        has_thumbnail: bool = False,
    ) -> DownloadPlan:
        """Use verified files for this ID, never history entries alone."""
        if request.from_livestream:
            return DownloadPlan(request.video_id, Status.SKIPPED, frozenset(), False)
        missing = request.requested - verified
        return DownloadPlan(
            request.video_id,
            Status.PENDING if missing else Status.COMPLETE,
            missing,
            request.thumbnail and not has_thumbnail,
        )
