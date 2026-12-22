"""Khớp neo, va chạm và mặt phẳng chiếu của sân khấu 2.5D."""

import json

import numpy as np
import pytest

from src.character.project import open_character
from src.character.storage import load_character, save_character
from src.motion.mouse import MouseSource
from src.rendering.affine import part_matrix
from src.rendering.perspective import MAX_YAW
from src.rendering.relief import Relief, cast_shadow
from src.rendering.scenery import CustomBackground
from src.rigging.mask_pose import REST_JOINTS
from src.stage.session import StageSession
from tools.sample_drawings import draw_character


@pytest.fixture()
def app():
    stage = StageSession(draw_character(), REST_JOINTS)
    stage.view.enabled = True
    return stage


@pytest.mark.parametrize("angle", [-MAX_YAW, -25, 0, 25, MAX_YAW])
def test_projected_part_ends_meet_at_exact_same_joints(app, angle):
    app.view.yaw = angle
    angles = {"upper_arm_l": 130, "forearm_l": -95, "thigh_r": 85}
    joints, deltas = app.skel.pose(angles, app.root0)
    camera = app.camera(app.root0)
    screen = camera.project(joints)
    for bone in app.skel.bones:
        name = bone["name"]
        part = app.parts[name]
        affine = part_matrix(part.anchor, joints[bone["start"]], deltas[name])
        plane, _ = camera.plane(bone, joints)
        for joint in (bone["start"], bone["end"]):
            xy = app.skel.rest[joint] - part.origin
            dest = plane @ np.append(affine @ np.append(xy, 1), 1)
            assert np.allclose(dest[:2] / dest[2], screen[joint], atol=1e-6)
    assert np.allclose(
        camera.unproject(screen["wrist_l"], "wrist_l"), joints["wrist_l"]
    )


@pytest.mark.parametrize("angle", [-MAX_YAW, -25, 25, MAX_YAW])
def test_mouse_at_target_scores_on_projected_forearm_only(app, angle, monkeypatch):
    app.view.yaw = angle
    app.set_mode("whack")
    target = app.game.target
    contacts = []
    update = app.game.update

    def register(hand):
        contacts.append(hand)
        return update(hand)

    monkeypatch.setattr(app.game, "update", register)
    pose = MouseSource(app).get(app, 0, target, {})
    app.step(*pose)
    assert app.game.score == 1
    # feedback nằm ở tâm đích. Khi xoay, ngón tay có thể chỉ chạm mép hình tròn.
    assert app.game.feedback[0] == target
    (x, y), = contacts
    assert app.last_alpha[y, x] > 10
    assert np.linalg.norm(np.subtract(target, (x, y))) <= app.game.radius
    if abs(angle) <= 25:
        assert app.last_alpha[target[1], target[0]] > 10
    app.step(*pose, redraw=True)
    assert app.game.score == 1 and app.frame_no == 1


def test_scene_switch_shadow_and_2d_restoration(app):
    pose = ({}, app.root0, set())
    app.view.enabled = False
    flat, _ = app.step(*pose)
    app.view.enabled = True
    app.view_time = 2
    right, _ = app.step(*pose)
    app.view_time = 6
    left, _ = app.step(*pose)
    assert not np.array_equal(left, right)
    assert not np.array_equal(left[:35], right[:35])
    app.view.enabled = False
    assert np.array_equal(flat, app.step(*pose)[0])
    app.view.enabled = True
    color = np.full_like(flat, 160)
    app.set_scene(CustomBackground(color))
    frame, _ = app.step(*pose)
    assert np.array_equal(frame[0], color[0]) and np.array_equal(app.bg, color)
    assert np.any((frame[..., 0] < 160) & (app.last_alpha == 0))
    assert not app.last_alpha[[0, -1]].any()


def test_saved_view_validates_angle_and_defaults_to_flat_for_old_files(tmp_path):
    p = open_character()
    p.view.turn(-10, 0)
    path = save_character(p, p.scene, tmp_path)
    assert load_character(path).view == p.view
    data = json.loads(path.read_text(encoding="utf8"))
    data["yaw"] = 80
    path.write_text(json.dumps(data), encoding="utf8")
    with pytest.raises(ValueError):
        load_character(path)
    del data["depth"], data["yaw"]
    path.write_text(json.dumps(data), encoding="utf8")
    assert not load_character(path).view.enabled


@pytest.mark.parametrize("angle", [-MAX_YAW, MAX_YAW])
def test_solid_has_visible_side_opposite_camera_and_keeps_alpha(app, angle):
    image = np.full((80, 80, 4), (150, 150, 150, 255), np.uint8)
    image[:, 0, 3] = 80
    original = image.copy()
    shape = Relief(image)
    app.view.yaw = angle
    camera = app.camera(app.root0)
    surface = shape.surface(image, 0, camera, 0)
    assert np.array_equal(surface[..., 3], original[..., 3])
    assert np.ptp(surface[10:70, 10:70, 0]) > 25
    layer, x, y = shape.extrude(surface, 40, 10, camera, 160)
    assert layer.shape[1] >= 95 and y == 10
    if angle > 0:
        assert x < 40 and x + layer.shape[1] == 120
    else:
        assert x == 40
    assert (layer[:, 1:-1, 3] > 0).all()
    assert np.array_equal(image, original)


def test_shadow_never_darkens_background_or_changes_interaction_mask():
    frame = np.full((40, 40, 3), 180, np.uint8)
    mask = np.zeros((40, 40), np.uint8)
    mask[:, :20] = 255
    before = mask.copy()
    cast_shadow(frame, mask, np.full((30, 30), 255, np.uint8), 3, 1)
    assert frame[19, 16, 1] < 150
    assert (frame[:, 20:] == 180).all()
    assert np.array_equal(mask, before)


def test_face_features_shift_with_angle_even_on_static_drawing(app):
    part = app.parts["head"]
    original = part.image.copy()
    texture = np.full_like(part.image, 255)
    texture[:, texture.shape[1] // 2 - 2 : texture.shape[1] // 2 + 2, :3] = 0
    positions = []
    for angle in (-34, 34):
        app.view.yaw = angle
        face = part.relief.surface(texture, 0, app.camera(app.root0), 0)
        row = face[face.shape[0] // 2]
        positions.append(np.flatnonzero((row[:, 3] == 255) & (row[:, 0] < 25)).mean())
    assert positions[1] - positions[0] > 12
    assert np.array_equal(part.image, original)
    app.update_mask(app.mask)
    assert app.parts["head"].relief is not part.relief
