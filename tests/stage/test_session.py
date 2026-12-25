"""Chạy cả ứng dụng (không cửa sổ) với nhiều nguồn điều khiển."""

import json

import numpy as np
import pytest

from src.character.background_removal import character_mask
from src.character.image_io import load_image
from src.games.autoplayer import BotSource
from src.motion.mouse import MouseSource
from src.motion.presets import PresetSource, load_motion
from src.paths import (
    EXPECTED,
    GAME_SPRITES,
    MOCHI_IMAGE,
    MOCHI_LAYERS,
    MOTIONS,
)
from src.rigging.mask_pose import REST_JOINTS, suggest_joints
from src.stage.headless import run_headless
from src.stage.session import StageSession
from tools.sample_drawings import draw_character


@pytest.fixture()
def app():
    d = draw_character()
    return StageSession(d, suggest_joints(character_mask(d)))


def test_preset_source_changes_the_picture(app):
    src, frames = PresetSource(app), []
    for i in range(0, 60, 30):
        a, r, v = src.get(app, i / 30, None, {})
        frames.append(app.step(a, r, v)[0])
    assert np.abs(frames[0].astype(int) - frames[1].astype(int)).sum() > 0


def test_mouse_reaches_target_and_scores_once(app):
    app.set_mode("whack")
    src = MouseSource(app)
    target = app.game.target
    a, r, v = src.get(app, 0, target, {})
    app.step(a, r, v)
    assert app.game.score == 1
    side, = v
    other = "l" if side == "r" else "r"
    assert app.joints[f"wrist_{other}"] == pytest.approx(
        app.skel.rest[f"wrist_{other}"] + (r - app.skel.rest["hip"])
    )
    for _ in range(20):  # giữ chuột tại chỗ cũ
        a, r, v = src.get(app, 0, target, {})
        app.step(a, r, v)
    assert app.game.score == 1


def test_arrow_keys_move_character(app):
    src = MouseSource(app)
    _, r0, _ = src.get(app, 0, None, {})
    _, r1, _ = src.get(app, 0, None, {"right": 1})
    assert r1[0] > r0[0]


def test_mouse_preview_keeps_imported_pose_and_alpha():
    drawing = draw_character()
    mask = character_mask(drawing)
    mask.flat[np.flatnonzero(mask)[0]] = 112
    joints = dict(REST_JOINTS, hip=(200.41, 300.25), elbow_l=(108.5, 182.4))
    app = StageSession(drawing, joints, mask)
    source = MouseSource(app)
    for cursor in (None, (420, 230), (205, 490)):
        app.step(*source.get(app, 0, cursor, {}))
        offset = np.subtract(app.root0, joints["hip"])
        for name, point in joints.items():
            assert app.joints[name] == pytest.approx(point + offset)
        x, y = np.rint(offset).astype(int)
        expected = np.zeros_like(app.last_alpha)
        rows, cols = mask.nonzero()
        expected[y + rows, x + cols] = mask[rows, cols]
        assert np.array_equal(app.last_alpha, expected)


def test_drag_keeps_elbow_bend_and_grab_offset():
    joints = dict(REST_JOINTS, elbow_r=(290, 161))
    app = StageSession(draw_character(), joints)
    source = MouseSource(app)
    app.step(*source.get(app, 0, None, {}))
    initial = app.joints
    grab = np.add(initial["wrist_r"], (11, 4))
    source.begin_drag(app, grab)
    source.move_drag(app, grab + (-2, 1))
    source.end_drag()
    app.step(*source.get(app, 0, None, {}))
    assert app.joints["wrist_r"] == pytest.approx(np.add(initial["wrist_r"], (-2, 1)))
    assert np.linalg.norm(np.subtract(initial["elbow_r"], app.joints["elbow_r"])) < 5
    assert app.joints["wrist_l"] == initial["wrist_l"]


@pytest.mark.parametrize("name", ["wave", "curl"])
def test_one_arm_preset_leaves_other_arm_in_original_pose(app, name):
    pose = PresetSource(app, selected=name).get(app, 0.5, None, {})
    app.step(*pose)
    offset = app.root0 - app.skel.rest["hip"]
    for joint in ("elbow_l", "wrist_l"):
        assert app.joints[joint] == pytest.approx(app.skel.rest[joint] + offset)


def test_obstacles_restart_with_first_frame(app):
    app.set_mode("obstacle")
    source = MouseSource(app)
    app.step(*source.get(app, 0, None, {}))
    assert app.frame_no == 1 and len(app.game.obstacles) == 1
    app.set_mode("preview")
    assert app.frame_no == 0 and app.game is None
    app.set_mode("obstacle")
    assert app.game.obstacles == [] and app.game.hits == 0
    app.step(*source.get(app, 0, None, {}))
    assert len(app.game.obstacles) == 1


def test_unknown_mode_preserves_active_game(app):
    app.set_mode("whack")
    current = app.game
    with pytest.raises(ValueError):
        app.set_mode("invalid")
    assert app.mode == "whack" and app.game is current


def test_bot_plays_whack_a_mole(app):
    app.set_mode("whack")
    run_headless(app, BotSource(app), 300)
    assert app.game.score >= 20


def test_bot_dodges_most_obstacles(app):
    app.set_mode("obstacle")
    run_headless(app, BotSource(app), 600)
    assert app.game.score >= 8 and app.game.score > 3 * app.game.hits


def test_collision_box_follows_character(app):
    app.set_mode("obstacle")
    src = MouseSource(app)
    a, r, v = src.get(app, 0, None, {})
    app.step(a, r, v)
    x0 = app.last_box[0]
    for _ in range(10):
        a, r, v = src.get(app, 0, None, {"left": 1})
        app.step(a, r, v)
    assert app.last_box[0] < x0 - 50  # vùng va chạm dời theo nhân vật


def test_horizontal_limit_keeps_wide_head_and_feet_visible():
    from src.character.project import open_character

    project = open_character()
    app = StageSession(project.prepared.drawing, project.joints, project.prepared.mask, sample=True)
    source = MouseSource(app)
    for direction, limit in zip(("left", "right"), app.x_limits):
        for i in range(100):
            pose = source.get(app, i / 30, None, {direction: True})
        app.step(*pose)
        assert not app.last_alpha[:, [0, -1]].any()
        assert pose[1][0] == limit
        assert app.joints["hip"] == pose[1]


def test_sample_files_exist_and_load():
    motion = load_motion(MOTIONS / "wave_right_arm.json")
    assert motion["fps"] == 30 and len(motion["frames"]) == 30
    joints = json.loads((EXPECTED / "sample_character_joints.json").read_text(encoding="utf-8"))
    assert len(joints) == 15


def test_character_and_game_images_load_outside_project_root(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    height, width, channels = load_image(MOCHI_IMAGE).shape
    assert channels == 4
    assert load_image(MOCHI_LAYERS).shape == (height, 10 * width, channels)
    for name in ("mole", "box", "hit"):
        assert load_image(GAME_SPRITES[name]).shape[2] == 4


def test_webcam_reports_missing_model_clearly():
    from src.motion.webcam_tracking import PoseTracker

    with pytest.raises(FileNotFoundError):
        PoseTracker("khong_co_file.task")


def test_preset_arms_and_side_steps(app):
    preset = PresetSource(app)
    angles, _, _ = preset.get(app, 6, None, {})
    assert angles["upper_arm_l"] == 180 and angles["upper_arm_r"] == 0
    right = preset.get(app, 9.75, None, {})[1]
    left = preset.get(app, 11.25, None, {})[1]
    assert left[0] < app.root0[0] < right[0] and left[1] == right[1]


@pytest.mark.parametrize("sample", ["drawing", "mochi"])
def test_keep_shoes_and_hands_inside_stage(sample, app):
    if sample == "mochi":
        from src.character.mochi import MOCHI_JOINTS, mochi

        app = StageSession(mochi(), MOCHI_JOINTS, sample=True)
    for name in ("step", "jump", "jacks"):
        src = PresetSource(app, selected=name)
        for t in (0, 0.2, 0.6, 0.75, 0.8):
            app.step(*src.get(app, t, None, {}))
            assert not app.last_alpha[[0, -1]].any(), (sample, name, t)
