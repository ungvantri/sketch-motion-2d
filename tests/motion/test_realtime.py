"""Luồng camera chậm, mẫu quá hạn và lọc thích ứng. Không truy cập thiết bị."""

import time
from queue import Empty, Queue
from threading import Event
from types import SimpleNamespace
from unittest.mock import Mock, patch

import numpy as np
import pytest

from src.motion.webcam import WebcamSource
from src.motion.webcam_tracking import PoseTracker, Smoother


def test_filter_responds_to_fast_moves_but_ignores_small_jitter():
    filt = Smoother(adaptive=True)
    assert filt.update("wrist", (0, 0), 1) == (0, 0)
    assert filt.update("wrist", (0.01, 0), 1) == (0.005, 0)
    assert filt.update("wrist", (0.8, 0), 1)[0] > 0.71
    assert filt.update("wrist", (0.9, 0), 0.1) is None
    assert filt.update("wrist", (0.3, 0), 1) == (0.3, 0)


def test_poll_between_results_does_not_refilter_or_extend_stale_hands():
    frame = np.zeros((12, 16, 3), np.uint8)
    lm = {
        f"{name}_r": ((x, 0.5), 1)
        for name, x in zip(("shoulder", "elbow", "wrist"), (0.4, 0.6, 0.8))
    }
    app = SimpleNamespace(root0=(400, 300), W=800, clamp_x=lambda x: x)
    with patch("src.motion.webcam.PoseTracker") as factory:
        factory.return_value.read.side_effect = [
            None,
            (frame, lm),
            None,
            (None, {}),
            None,
        ]
        source = WebcamSource(app, "fake")
        assert not source.get(app, 0, None, {})[2]
        pose = source.get(app, 0, None, {})
        assert pose[2] == {"r"} and source.preview is frame
        assert source.get(app, 0, None, {}) is pose
        assert not source.get(app, 0, None, {})[2] and source.preview is None
        assert not source.get(app, 0, None, {})[2] and source.misses == 1


def test_blocked_inference_skips_backlog_and_pairs_image_with_landmarks():
    frames = Queue()
    captured = Event()
    started, resume = Event(), Event()
    camera, detector = Mock(), Mock()

    def grab():
        # Sau khi gửi ảnh thứ ba, lượt đọc kế tiếp chứng minh ảnh đã ở ô chờ.
        if camera.read.call_count == 4:
            captured.set()
        try:
            i = frames.get(timeout=0.1)
        except Empty:
            return False, None
        return True, np.full((12, 16, 3), i, np.uint8)

    def detect(frame):
        if frame[0, 0, 0] == 1:
            started.set()
            assert resume.wait(2)
        return frame, {"nose": ((0.5, 0.5), int(frame[0, 0, 0]))}

    camera.read.side_effect, detector.detect.side_effect = grab, detect
    with (
        patch("cv2.VideoCapture", return_value=camera),
        patch("src.motion.webcam_tracking.PoseDetector", return_value=detector),
    ):
        tracker = PoseTracker("fake")
        try:
            frames.put(1)
            assert started.wait(1)
            frames.put(2)
            frames.put(3)
            assert captured.wait(1)
            assert tracker.read() is None
            resume.set()
            deadline = time.monotonic() + 1
            while time.monotonic() < deadline:
                result = tracker.read()
                if (
                    result is not None
                    and result[0] is not None
                    and result[0][0, 0, 0] == 3
                ):
                    break
                time.sleep(0.001)
            else:
                pytest.fail("Không nhận được khung mới nhất")
            assert result[1]["nose"][1] == 3
            assert detector.detect.call_count == 2
            with patch(
                "src.motion.webcam_tracking.time.monotonic", return_value=deadline + 1
            ):
                assert tracker.read() == (None, {})
        finally:
            resume.set()
            tracker.close()
    camera.release.assert_called_once()
    detector.close.assert_called_once()


def test_worker_failure_is_forwarded_and_releases_camera():
    camera, detector = Mock(), Mock()
    failed = Event()

    def disconnect():
        failed.set()
        raise OSError("đã ngắt kết nối")

    camera.read.side_effect = disconnect
    with (
        patch("cv2.VideoCapture", return_value=camera),
        patch("src.motion.webcam_tracking.PoseDetector", return_value=detector),
    ):
        tracker = PoseTracker("fake")
        assert failed.wait(1)
        tracker.close()
        with pytest.raises(RuntimeError, match="webcam"):
            tracker.read()
    camera.release.assert_called_once()
    detector.close.assert_called_once()
