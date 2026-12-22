"""Video cục bộ, cùng thời điểm cho ảnh, xương và vùng tương tác."""

from types import SimpleNamespace
from unittest.mock import Mock

import cv2
import numpy as np
import pytest

from src.character.project import open_character
from src.motion.video import VideoSource
from src.motion.webcam_tracking import PoseDetector
from src.paths import PROJECT_ROOT, WEBCAM_MODEL
from src.stage.session import StageSession


@pytest.fixture
def app():
    project = open_character()
    return StageSession(
        project.prepared.drawing, project.joints, project.prepared.mask, sample=True
    )


def make_clip(path, fps):
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), fps, (96, 64))
    assert writer.isOpened()
    try:
        for index in range(6):
            writer.write(np.full((64, 96, 3), index * 30, np.uint8))
    finally:
        writer.release()
    return path


def test_video_keeps_picture_orientation_and_uses_clip_time():
    detector = PoseDetector.__new__(PoseDetector)
    detector.mp, detector.landmarker = Mock(), Mock()
    detector.t_ms = 0
    lm = [SimpleNamespace(x=0.3, y=0.2, visibility=1, presence=1)] * 33
    lm[16] = SimpleNamespace(x=0.15, y=0.4, visibility=0.8, presence=0.9)
    detector.landmarker.detect_for_video.return_value.pose_landmarks = [lm]
    frame = np.zeros((60, 90, 3), np.uint8)
    frame[:, :10] = 255
    image, points = detector.detect(frame, mirror=False, timestamp_ms=375)
    assert image is frame and points["wrist_l"] == ((0.15, 0.4), 0.8)
    assert points["nose"][0] == (0.3, 0.2)
    assert detector.landmarker.detect_for_video.call_args.args[1] == 375


@pytest.mark.parametrize(
    "fps,indices", [(15, [0, 0, 1, 1, 2, 2]), (60, [0, 2, 4, 0, 2, 4])]
)
def test_frame_rate_pause_replay_and_missing_hand(
    app, tmp_path, monkeypatch, fps, indices
):
    path = make_clip(tmp_path / "nhảy.avi", fps)
    # So với chính các ảnh giải mã, tránh coi sai số nén MJPEG là sai khung.
    reader = cv2.VideoCapture(str(path), cv2.CAP_FFMPEG)
    reference = [reader.read()[1] for _ in range(6)]
    reader.release()
    stamps = []
    detector = Mock(t_ms=0)

    def infer(frame, *, mirror, timestamp_ms):
        assert not mirror
        stamps.append(timestamp_ms)
        detector.t_ms = timestamp_ms
        lm = {}
        if not frame[0, 0, 0]:
            lm = {
                name + "_l": ((u, 0.5), 1)
                for name, u in (("shoulder", 0.4), ("elbow", 0.3), ("wrist", 0.2))
            }
        return frame, lm

    detector.detect.side_effect = infer
    monkeypatch.setattr("src.motion.video.PoseDetector", lambda model: detector)
    source = VideoSource(app, path)
    try:
        assert source.frames == 180 // fps
        for i, expected in enumerate(indices):
            pose = source.get(app, i / 30, None, {})
            assert source.get(app, i / 30, None, {}) is pose
            assert np.array_equal(source.preview, reference[expected])
            assert source.hands_visible == (expected == 0)
            assert not source.hips_visible
            # Có thể giữ góc để hiển thị, nhưng tay đã khuất phải ngừng chấm điểm.
            assert "forearm_l" in pose[0]
            assert bool(source.preview_points) == (expected == 0)
        source.get(app, 0, None, {})
        assert source.position == 0 and source.hands_visible
    finally:
        source.close()
    assert not source.cap.isOpened()
    detector.close.assert_called_once()
    assert stamps == sorted(set(stamps))


def test_bad_clip_or_model_releases_file(app, tmp_path, monkeypatch):
    path = tmp_path / "lỗi.mp4"
    path.write_bytes(b"broken")
    detector = Mock(side_effect=FileNotFoundError("model"))
    monkeypatch.setattr("src.motion.video.PoseDetector", detector)
    with pytest.raises(ValueError):
        VideoSource(app, path)
    detector.assert_not_called()
    valid = make_clip(tmp_path / "valid.avi", 30)
    with pytest.raises(FileNotFoundError):
        VideoSource(app, valid)
    valid.rename(tmp_path / "renamed.avi")


@pytest.mark.skipif(
    not WEBCAM_MODEL.exists(), reason="Chưa có MediaPipe Pose Landmarker"
)
def test_demo_clip_moves_mochi_without_a_camera(app, monkeypatch):
    original = cv2.VideoCapture
    calls = []

    def local(path, *args):
        assert isinstance(path, str)
        calls.append(path)
        return original(path, *args)

    monkeypatch.setattr(cv2, "VideoCapture", local)
    path = PROJECT_ROOT / "test-app/jumping-jacks.mp4"
    source = VideoSource(app, path)
    try:
        assert source.frames == 225
        high, low, hips = False, False, []
        for i in range(46):
            pose = source.get(app, i / 30, None, {})
            app.step(*pose)
            if source.hands_visible:
                high |= app.joints["wrist_l"][1] < app.joints["shoulder_l"][1] - 25
                low |= app.joints["wrist_l"][1] > app.joints["shoulder_l"][1] + 25
            hips.append(pose[1][1])
        assert high and low and np.ptp(hips) > 8
        assert calls == [str(path)]
    finally:
        source.close()
