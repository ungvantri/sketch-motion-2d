import math

import numpy as np
import pytest

from src.character.project import open_character
from src.motion.presets import PresetSource, load_motion
from src.paths import MOTIONS
from src.stage.session import StageSession


def test_each_motion_can_loop_and_preserves_bone_lengths():
    p = open_character()
    app = StageSession(p.prepared.drawing, p.joints, p.prepared.mask, sample=True)
    source = PresetSource(app, load_motion(MOTIONS / "wave_right_arm.json"))
    assert len(source.sequence) == 12
    for name in source.sequence:
        source.select(name)
        poses = []
        for t in (0, 0.38, 0.75, 1.5, 7.1):
            angles, root, valid = source.get(app, t, None, {})
            joints, _ = app.skel.pose(angles, root)
            assert valid == {"l", "r"}
            for bone in app.skel.bones:
                length = math.dist(joints[bone["start"]], joints[bone["end"]])
                assert length == pytest.approx(bone["length"])
            poses.append(list(joints.values()))
        assert source.selected == name
        assert any(not np.allclose(poses[0], pose) for pose in poses[1:])
    with pytest.raises(ValueError):
        source.select("unknown")


def test_auto_joins_each_motion_and_missing_file():
    p = open_character()
    app = StageSession(p.prepared.drawing, p.joints)
    source = PresetSource(app)
    assert "file" not in source.choices
    for i in range(1, len(source.sequence) + 1):
        before = app.skel.pose(*source.pose(app, "auto", i * 3 - 1e-5))[0]
        after = app.skel.pose(*source.pose(app, "auto", i * 3))[0]
        assert max(math.dist(before[k], after[k]) for k in before) < 0.1


def test_manual_change_starts_at_visible_pose_and_joins_target():
    p = open_character()
    app = StageSession(p.prepared.drawing, p.joints, p.prepared.mask, sample=True)
    source = PresetSource(app, selected="step")
    app.step(*source.get(app, 0.75, None, {}))
    before = app.joints.copy()
    source.select("dance", transition_from=app)
    app.step(*source.get(app, 0, None, {}))
    assert max(math.dist(before[k], app.joints[k]) for k in before) < 1e-4
    app.step(*source.get(app, 0.35, None, {}))
    target = app.skel.pose(*source.pose(app, "dance", 0.35))[0]
    assert app.joints == target
    assert source.transition is None


@pytest.mark.parametrize("name", ["jump", "jacks", "dance"])
def test_shoes_stay_inside_stage_during_bends(name):
    project = open_character()
    app = StageSession(project.prepared.drawing, project.joints, project.prepared.mask, sample=True)
    preset = PresetSource(app, selected=name)
    for i in range(45):
        app.step(*preset.get(app, i / 30, None, {}))
        assert not app.last_alpha[-1].any(), (name, i)


@pytest.mark.parametrize(
    "text",
    [
        "{",
        '{"fps":0,"frames":[{}]}',
        '{"fps":30,"frames":[]}',
        '{"fps":30,"frames":[{"forearm_r":90}]}',
        '{"fps":30,"frames":[{"forearm_r":0,"upper_arm_r":NaN}]}',
    ],
)
def test_invalid_motion_cannot_crash_animation(tmp_path, text):
    path = tmp_path / "motion.json"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError, match="FPS"):
        load_motion(path)
