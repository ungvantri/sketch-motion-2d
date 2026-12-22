"""Ảnh webcam và xương hiện cùng lượt. Không dùng thiết bị hoặc ảnh cá nhân."""

import os
from types import SimpleNamespace
from unittest.mock import Mock, patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import numpy as np
import pygame as pg
import pytest

from src.character.mochi import MOCHI_JOINTS, mochi
from src.motion.mouse import MouseSource
from src.motion.webcam import WebcamSource
from src.motion.webcam_tracking import PoseDetector, PoseTracker
from src.paths import WEBCAM_MODEL
from src.stage.playback import run_app
from src.stage.session import StageSession
from src.stage.webcam_preview import VIDEO, draw_preview
from src.ui.display import close_display
from src.ui.studio import SIZE, STAGE


@pytest.fixture()
def screen():
    pg.init()
    yield pg.display.set_mode(SIZE)
    close_display()


@pytest.fixture()
def app():
    return StageSession(mochi(), MOCHI_JOINTS, sample=True)


def test_mirror_image_and_leg_landmark_together():
    tracker = PoseDetector.__new__(PoseDetector)
    tracker.mp, tracker.landmarker = Mock(), Mock()
    tracker.t_ms = 0
    frame = np.zeros((240, 320, 3), np.uint8)
    frame[:, :160] = (12, 45, 86)
    landmarks = [SimpleNamespace(x=0.5, y=0.5, visibility=0.0, presence=None) for _ in range(33)]
    landmarks[26] = SimpleNamespace(x=0.25, y=0.75, visibility=0.98, presence=1.0)
    landmarks[16] = SimpleNamespace(x=0.20, y=0.25, visibility=1.0, presence=0.1)
    tracker.landmarker.detect_for_video.return_value.pose_landmarks = [landmarks]
    mirrored, points = tracker.detect(frame)
    assert points["wrist_r"][1] == 0.1
    assert points["knee_r"] == ((0.75, 0.75), 0.98)
    assert tuple(mirrored[180, 240]) == (12, 45, 86)
    assert tuple(mirrored[180, 80]) == (0, 0, 0)


def test_wrong_weights_never_open_camera(tmp_path):
    path = tmp_path / "mau.task"
    path.write_bytes(b"not a model")
    with patch("cv2.VideoCapture") as camera, pytest.raises(ValueError, match="Sai trọng số"):
        PoseTracker(path)
    camera.assert_not_called()


@pytest.mark.skipif(not WEBCAM_MODEL.is_file(), reason="Chưa tải mô hình MediaPipe")
def test_installed_detector_rejects_empty_frames_without_camera():
    pytest.importorskip("mediapipe")
    with patch("cv2.VideoCapture") as camera:
        detector = PoseDetector(WEBCAM_MODEL)
        try:
            with patch("time.monotonic_ns", return_value=50_000_000):
                for t in (50, 51):
                    _, points = detector.detect(np.zeros((240, 320, 3), np.uint8))
                    assert not points and detector.t_ms == t
        finally:
            detector.close()
    camera.assert_not_called()


def test_lost_hip_stops_obstacles_until_recovery(screen, app, monkeypatch):
    frame = np.zeros((240, 320, 3), np.uint8)
    hips = {"hip_l": ((0.35, 0.55), 0.9), "hip_r": ((0.65, 0.55), 0.9)}
    app.set_mode("obstacle")
    app.game.spawn(20)
    app.game.obstacles[0]["y"] = app.H - 5

    def events():
        yield []
        yield []
        assert app.frame_no == 0 and app.game.score == app.game.hits == 0
        assert app.game.obstacles[0]["y"] == app.H - 5
        yield []
        assert app.frame_no == 1 and app.game.score == 1
        yield [pg.event.Event(pg.QUIT)]

    monkeypatch.setattr(pg.event, "get", events().__next__)
    with patch("src.motion.webcam.PoseTracker") as factory:
        factory.return_value.read.side_effect = [(None, {}), (frame, {"hip_l": hips["hip_l"]}), (frame, hips)]
        run_app(
            app, {"mouse": MouseSource(app)}, first="webcam", webcam_factory=lambda: WebcamSource(app, "test")
        )


def test_preview_replaces_missing_points_and_dropped_frames(app):
    frame = np.zeros((240, 320, 3), np.uint8)
    points = {"elbow_r": ((0.6, 0.5), 0.95), "wrist_r": ((0.8, 0.4), 0.9)}
    with patch("src.motion.webcam.PoseTracker") as factory:
        tracker = factory.return_value
        tracker.read.side_effect = [
            (frame, points),
            (
                frame,
                {"elbow_r": ((0, 0), 0.9), "wrist_r": ((0.8, 0.4), 0.1), "ankle_l": ((1.1, 1.1), 1.0)},
            ),
            (frame, {}),
            (None, {}),
        ]
        source = WebcamSource(app, "test")
        source.get(app, 0, None, {})
        assert source.preview_points["wrist_r"] == (0.8, 0.4)
        _, _, valid = source.get(app, 1, None, {})
        assert source.preview_points == {"elbow_r": (0, 0)}
        assert not valid
        source.get(app, 2, None, {})
        assert source.preview is frame and not source.preview_points
        source.get(app, 3, None, {})
        assert source.preview is None and not source.preview_points


@pytest.mark.parametrize("size", [(640, 480), (1280, 720), (360, 640)])
def test_preview_aspect_color_and_bone_alignment(screen, size):
    w, h = size
    frame = np.full((h, w, 3), (9, 60, 105), np.uint8)
    pts = {"hip_l": (0.25, 0.25), "knee_l": (0.25, 0.75)}
    draw_preview(screen, frame, pts)
    rect = pg.Rect(0, 0, w, h).fit(VIDEO)
    assert not VIDEO.colliderect(STAGE)
    x = rect.left + round((rect.width - 1) / 4)
    assert screen.get_at((x, rect.centery))[:3] == (83, 250, 185)
    assert screen.get_at((x, rect.top + round((rect.height - 1) / 4)))[:3] == (244, 107, 32)
    assert screen.get_at(rect.center)[:3] == (105, 60, 9)
    assert np.all(frame == (9, 60, 105))
    draw_preview(screen, frame, {"hip_l": pts["hip_l"]})
    assert screen.get_at((x, rect.centery))[:3] == (105, 60, 9)
    draw_preview(screen, None, {})
    assert screen.get_at((rect.centerx, rect.top + 6))[:3] != (105, 60, 9)


def test_play_pause_and_switch_closes_preview(screen, app, monkeypatch):
    frame = np.full((240, 320, 3), (9, 60, 105), np.uint8)
    colors = []

    def events():
        yield [pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=(1114, 464))]
        colors.append(screen.get_at(VIDEO.center)[:3])
        yield [pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE)]
        colors.append(screen.get_at(VIDEO.center)[:3])
        yield [pg.event.Event(pg.KEYDOWN, key=pg.K_TAB)]
        colors.append(screen.get_at(VIDEO.center)[:3])
        yield [pg.event.Event(pg.QUIT)]

    monkeypatch.setattr(pg.event, "get", events().__next__)
    with patch("src.motion.webcam.PoseTracker") as factory:
        tracker = factory.return_value
        tracker.read.return_value = frame, {}
        run_app(app, {"mouse": MouseSource(app)}, webcam_factory=lambda: WebcamSource(app, "test"))
        tracker.read.assert_called_once()
        tracker.close.assert_called_once()
    assert colors[0] == colors[1] == (105, 60, 9)
    assert colors[2] != colors[1]


def test_outside_wrist_is_never_valid_and_knee_drives_leg(app):
    frame = np.zeros((240, 320, 3), np.uint8)
    points = {
        "elbow_r": ((0.6, 0.5), 0.95),
        "wrist_r": ((1.2, 0.4), 0.99),
        "knee_l": ((0.3, 0.7), 0.9),
        "ankle_l": ((0.3, 0.9), 0.9),
    }
    with patch("src.motion.webcam.PoseTracker") as factory:
        factory.return_value.read.return_value = frame, points
        source = WebcamSource(app, "test")
        angles, _, valid = source.get(app, 0, None, {})
        assert not valid and "wrist_r" not in source.preview_points
        assert angles["shin_l"] == 90


def test_camera_loss_releases_device_and_allows_retry(screen, app, monkeypatch):
    frames = iter([[], [pg.event.Event(pg.KEYDOWN, key=pg.K_TAB)], [pg.event.Event(pg.QUIT)]])
    monkeypatch.setattr(pg.event, "get", lambda: next(frames))
    lost, recovered = Mock(), Mock()
    lost.get.side_effect = RuntimeError("Camera disconnected")
    recovered.get.return_value = ({}, app.root0, set())
    recovered.preview = None
    recovered.name = "webcam"
    cameras = iter([lost, recovered])
    run_app(app, {"mouse": MouseSource(app)}, first="webcam", webcam_factory=lambda: next(cameras))
    lost.close.assert_called_once()
    recovered.get.assert_called_once()
    recovered.close.assert_called_once()
