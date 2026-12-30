"""Order candidates after the engine has evaluated source quality."""

from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Candidate:
    format_id: str
    container: str
    quality_rank: int  # Higher is better. Equal ranks mean equivalent source quality.


def select_best(candidates: Iterable[Candidate]) -> Candidate:
    """Keep source order for ties outside the MP4/MKV preference."""
    def priority(candidate: Candidate) -> tuple[int, int]:
        extension = candidate.container.lower().lstrip(".")
        return candidate.quality_rank, {"mp4": 2, "mkv": 1}.get(extension, 0)

    return max(candidates, key=priority)
