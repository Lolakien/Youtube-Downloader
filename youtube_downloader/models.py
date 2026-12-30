"""Pure decisions over a single Video ID. No filesystem or network access."""

from dataclasses import dataclass
from enum import StrEnum


class SourceKind(StrEnum):
    CHANNEL = "channel"
    PLAYLIST = "playlist"
    SINGLE_VIDEO = "single_video"


class Output(StrEnum):
    VIDEO = "video"
    AUDIO = "audio"


class Status(StrEnum):
    PENDING = "pending"
    COMPLETE = "complete"
    SKIPPED = "skipped"


@dataclass(frozen=True, slots=True)
class VideoRequest:
    video_id: str
    requested: frozenset[Output]
    thumbnail: bool = False
    from_livestream: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.video_id, str) or not self.video_id.strip():
            raise ValueError("A Video ID is required.")
        if not isinstance(self.requested, frozenset) or not self.requested:
            raise ValueError("Request at least one output as a frozenset.")
        if not all(isinstance(item, Output) for item in self.requested):
            raise ValueError("Unsupported output.")


@dataclass(frozen=True, slots=True)
class DownloadPlan:
    video_id: str
    status: Status
    missing: frozenset[Output]
    thumbnail_needed: bool
