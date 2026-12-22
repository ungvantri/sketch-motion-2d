"""Kiểm tra video đã đóng bằng bộ giải mã độc lập với lệnh ghi."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import cv2
import numpy as np
import pygame as pg
import pytest

import main
from src.character.project import open_character
from src.motion.mouse import MouseSource
from src.motion.presets import PresetSource
from src.paths import PROJECT_ROOT
from src.stage import recording
from src.stage.playback import run_app
from src.stage.session import StageSession
from src.ui.display import close_display
from src.ui.studio import SIZE


def read_video(path, n):
    capture = cv2.VideoCapture(str(path))
    try:
        assert capture.isOpened() and capture.get(cv2.CAP_PROP_FPS) == 30
        assert int(capture.get(cv2.CAP_PROP_FRAME_COUNT)) == n
        frames = [capture.read()[1] for _ in range(n)]
        assert all(f.shape == (600, 800, 3) for f in frames)
        assert not capture.read()[0]
        return frames
    finally:
        capture.release()


def test_headless_mp4_and_existing_video_is_not_overwritten(tmp_path):
    path = tmp_path / "động tác" / "bật nhảy.mp4"
    args = ["--sample", "--preset", "jump", "--speed", "1.5", "--auto", "16", "--video", str(path)]
    main.main(args)
    frames = read_video(path, 16)
    assert np.abs(frames[0].astype(float) - frames[-1]).mean() > 4
    previous = path.read_bytes()
    with pytest.raises(SystemExit):
        main.main(args)
    assert path.read_bytes() == previous
    with pytest.raises(SystemExit):
        main.main(["--video", str(path)])


def test_empty_capture_and_invalid_frame_leave_no_files(tmp_path):
    r = recording.Recorder((800, 600), 30)
    r.start(tmp_path / "test.mp4")
    assert r.stop() is None and not r.active
    r.start(tmp_path / "test.mp4")
    with pytest.raises(ValueError):
        r.write(np.zeros((300, 400, 3), np.uint8))
    assert not r.active and not list(tmp_path.iterdir())


@pytest.fixture()
def stage(tmp_path, monkeypatch):
    pg.init()
    pg.display.set_mode(SIZE)
    monkeypatch.setattr(recording, "VIDEOS", tmp_path)
    p = open_character()
    yield StageSession(p.prepared.drawing, p.joints, p.prepared.mask, sample=True)
    close_display()


def key(code):
    return pg.event.Event(pg.KEYDOWN, key=code)


def click(x, y):
    return pg.event.Event(pg.MOUSEBUTTONDOWN, pos=(x, y), button=1)


def test_open_replace_and_pause_video_on_stage(stage, monkeypatch, tmp_path):
    from unittest.mock import Mock

    clip = PROJECT_ROOT / "test-app/jumping-jacks.mp4"
    broken = tmp_path / "hỏng.mp4"
    broken.write_bytes(b"bad")
    picker = Mock(side_effect=[str(clip), ""])
    monkeypatch.setattr("src.stage.playback.select_path", picker)
    detectors = []

    def detector(model):
        stub = Mock(t_ms=0)
        stub.detect.side_effect = lambda frame, **kwargs: (frame, {})
        detectors.append(stub)
        return stub

    monkeypatch.setattr("src.motion.video.PoseDetector", detector)
    webcam = Mock(side_effect=AssertionError("Không tự mở webcam"))
    events = iter([
        [click(1090, 422)],
        [key(pg.K_SPACE)],
        [key(pg.K_o)],  # hủy chọn
        [pg.event.Event(pg.DROPFILE, file=str(broken))],
        [key(pg.K_SPACE)],
        [pg.event.Event(pg.DROPFILE, file=str(clip))],
        [key(pg.K_BACKSPACE)],
    ])
    monkeypatch.setattr(pg.event, "get", events.__next__)
    result = run_app(stage, {"mouse": MouseSource(stage)}, webcam_factory=webcam)
    assert result == "edit" and stage.source == "video" and stage.motion_video == clip
    assert stage.frame_no == 3 and picker.call_count == 2
    assert len(detectors) == 2
    for stub in detectors:
        stub.close.assert_called_once()
    webcam.assert_not_called()


def test_export_full_video_without_auto(tmp_path, monkeypatch):
    from unittest.mock import Mock

    clip = PROJECT_ROOT / "test-app/jumping-jacks.mp4"
    output = tmp_path / "một lượt.mp4"
    detector = Mock(t_ms=0)
    detector.detect.side_effect = lambda frame, **kwargs: (frame, {})
    monkeypatch.setattr("src.motion.video.PoseDetector", lambda model: detector)
    main.main(["--sample", "--motion-video", str(clip), "--video", str(output)])
    detector.close.assert_called_once()
    assert detector.detect.call_count == 180
    reader = cv2.VideoCapture(str(output))
    try:
        assert reader.get(cv2.CAP_PROP_FRAME_COUNT) == 225
        assert reader.get(cv2.CAP_PROP_FPS) == 30
    finally:
        reader.release()
    with pytest.raises(SystemExit):
        main.main(["--sample", "--motion-video", str(clip), "--preset", "dance"])


def test_click_record_skip_pause_help_picker_and_stop(stage, tmp_path, monkeypatch):
    preset = PresetSource(stage)
    steps = iter(
        [
            [click(1024, 463)],
            [click(614, 368)],
            [click(1111, 119)],
            [click(668, 746)],
            [],
            [key(pg.K_SPACE)],
            [],
            [key(pg.K_SPACE)],
            [key(pg.K_F1)],
            [],
            [key(pg.K_F1)],
            [key(pg.K_m)],
            [],
            [key(pg.K_ESCAPE)],
            [click(668, 746)],
            [key(pg.K_HOME)],
        ]
    )
    monkeypatch.setattr(pg.event, "get", steps.__next__)
    result = run_app(stage, {"mouse": MouseSource(stage), "preset": preset, "webcam": None})
    assert result == "home" and preset.selected == "jump" and preset.speed == 1.5
    read_video(next(tmp_path.glob("*.mp4")), 5)


@pytest.mark.parametrize("exit_key", [pg.K_HOME, pg.K_BACKSPACE, pg.K_ESCAPE])
def test_video_closes_on_exit_and_excludes_ui(stage, tmp_path, monkeypatch, exit_key):
    steps = iter([[key(pg.K_r)], [], [key(exit_key)]])
    monkeypatch.setattr(pg.event, "get", steps.__next__)
    stage.set_mode("obstacle")
    run_app(stage, {"mouse": MouseSource(stage)})
    frames = read_video(next(tmp_path.glob("*.mp4")), 2)
    # Vùng hiển thị điểm trên sân khấu chỉ còn ảnh nền trong video.
    assert np.abs(frames[0][18:60, 30:200].astype(float) - stage.bg[18:60, 30:200]).mean() < 5


def test_end_card_replays_and_keeps_record(stage, monkeypatch, tmp_path):
    stage.set_mode("whack")
    stage.game.remaining = 1
    stage.game.score = 42
    steps = iter([[key(pg.K_r)], [], [click(520, 486)], [key(pg.K_HOME)]])
    monkeypatch.setattr(pg.event, "get", steps.__next__)
    run_app(stage, {"mouse": MouseSource(stage)})
    assert stage.game.score == 0 and stage.frame_no == 1 and stage.records["whack"] == 42
    read_video(next(tmp_path.glob("*.mp4")), 1)


def test_webcam_without_visible_hands_freezes_clock(stage):
    stage.set_mode("whack")
    stage.step({}, stage.root0, set(), hands_visible=False)
    assert stage.game.remaining == stage.game.ROUND_FRAMES and stage.frame_no == 0
    stage.step({}, stage.root0, {"l"})
    assert stage.game.remaining == stage.game.ROUND_FRAMES - 1


def test_quick_switch_during_recording_uses_same_video(stage, tmp_path, monkeypatch):
    preset = PresetSource(stage, selected="step")
    steps = iter([[key(pg.K_r)], [], [key(pg.K_RIGHTBRACKET)], [], [key(pg.K_r)], [key(pg.K_HOME)]])
    monkeypatch.setattr(pg.event, "get", steps.__next__)
    run_app(stage, {"preset": preset}, first="preset")
    assert preset.selected == "march"
    paths = list(tmp_path.glob("*.mp4"))
    assert len(paths) == 1
    frames = read_video(paths[0], 4)
    assert cv2.absdiff(frames[1], frames[2]).mean() < 1.0


def test_open_and_close_motion_dialog_in_one_event_batch(stage, monkeypatch):
    steps = iter([[key(pg.K_m), key(pg.K_ESCAPE)], [key(pg.K_HOME)]])
    monkeypatch.setattr(pg.event, "get", steps.__next__)
    assert run_app(stage, {"preset": PresetSource(stage)}, first="preset") == "home"


@pytest.mark.parametrize("exit_key", [pg.K_HOME, pg.K_BACKSPACE, pg.K_ESCAPE])
def test_video_save_failure_keeps_stage_usable(stage, tmp_path, monkeypatch, exit_key):
    from src.ui.studio import Studio

    messages = []
    original_stop = recording.Recorder.stop

    def stop_with_error(recorder):
        original_stop(recorder, discard=True)
        raise OSError("Lỗi ghi ổ đĩa")

    monkeypatch.setattr(recording.Recorder, "stop", stop_with_error)
    monkeypatch.setattr(Studio, "notify", lambda _, message: messages.append(message))
    steps = iter([[key(pg.K_r)], [key(exit_key)], [key(pg.K_2)], [key(pg.K_HOME)]])
    monkeypatch.setattr(pg.event, "get", steps.__next__)
    assert run_app(stage, {"mouse": MouseSource(stage)}) == "home"
    assert stage.mode == "whack" and "Lỗi ghi ổ đĩa" in messages[-1]
    assert not list(tmp_path.iterdir())
