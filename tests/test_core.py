import unittest

from youtube_downloader.controller import Controller
from youtube_downloader.models import Output, Status, VideoRequest
from youtube_downloader.quality import Candidate, select_best

BOTH = frozenset(Output)
VIDEO = frozenset({Output.VIDEO})
AUDIO = frozenset({Output.AUDIO})


class PlanTests(unittest.TestCase):
    def test_invalid_request(self):
        for video_id, outputs in ((" ", BOTH), ("id", frozenset()), ("id", {"video"}),
                                  ("id", frozenset({"subtitle"}))):
            with self.subTest(video_id=video_id, outputs=outputs):
                with self.assertRaises(ValueError):
                    VideoRequest(video_id, outputs)

    def test_full_request(self):
        plan = Controller.plan(VideoRequest("id1", BOTH, thumbnail=True))
        self.assertEqual(plan.video_id, "id1")
        self.assertEqual(plan.status, Status.PENDING)
        self.assertEqual(plan.missing, BOTH)
        self.assertTrue(plan.thumbnail_needed)

    def test_only_missing_media_are_scheduled(self):
        for existing, missing in ((VIDEO, AUDIO), (AUDIO, VIDEO)):
            with self.subTest(existing=existing):
                plan = Controller.plan(VideoRequest("id", BOTH), verified=existing)
                self.assertEqual(plan.status, Status.PENDING)
                self.assertEqual(plan.missing, missing)

    def test_thumbnail_can_be_retried_without_redownloading_media(self):
        plan = Controller.plan(VideoRequest("id", BOTH, thumbnail=True), verified=BOTH)
        self.assertEqual(plan.status, Status.COMPLETE)
        self.assertFalse(plan.missing)
        self.assertTrue(plan.thumbnail_needed)

    def test_verified_thumbnail_and_extra_audio_are_ignored(self):
        plan = Controller.plan(
            VideoRequest("id", VIDEO, thumbnail=True), verified=BOTH, has_thumbnail=True
        )
        self.assertFalse(plan.thumbnail_needed)
        self.assertEqual(plan.status, Status.COMPLETE)
        self.assertFalse(plan.missing)

    def test_no_thumbnail_by_default(self):
        self.assertFalse(Controller.plan(VideoRequest("id", AUDIO)).thumbnail_needed)

    def test_livestream_origin_is_excluded(self):
        request = VideoRequest("id", BOTH, thumbnail=True, from_livestream=True)
        plan = Controller.plan(request)
        self.assertEqual(plan.status, Status.SKIPPED)
        self.assertFalse(plan.missing)
        self.assertFalse(plan.thumbnail_needed)


class QualityTests(unittest.TestCase):
    def test_quality_wins_over_container(self):
        best = Candidate("a", "webm", 3)
        self.assertIs(select_best([Candidate("b", "mp4", 2), best]), best)

    def test_container_tie_break(self):
        candidates = [Candidate(ext, ext, 4) for ext in ("MP4", ".MKV", "webm", "mov")]
        for index, expected in enumerate(candidates):
            with self.subTest(expected=expected):
                self.assertIs(select_best(candidates[index:]), expected)
        self.assertEqual(select_best(reversed(candidates)).format_id, "MP4")

    def test_empty_candidates(self):
        with self.assertRaises(ValueError):
            select_best([])
