"""Lưu vị trí khớp, mặt nạ và ảnh mà không mở thiết bị hay chạy lại mô hình."""

import json

import numpy as np
import pytest

from src.character.project import open_character
from src.character.storage import load_character, save_character
from src.paths import DRAWINGS
from src.rendering.scenery import load_background


def test_round_trip_mask_and_edited_joints(tmp_path):
    project = open_character()
    project.joints["elbow_l"] = (121.5, 200.25)
    project.prepared.mask[180:185, 197:201] = 0
    project.source = "webcam"
    project.mode = "whack"
    path = save_character(project, "sunset", tmp_path / "nhân vật")
    restored = load_character(path)
    assert restored.scene == "sunset" and restored.origin == "sample"
    assert restored.source is None and restored.mode is None
    assert np.array_equal(restored.prepared.mask, project.prepared.mask)
    assert np.array_equal(restored.prepared.original, project.prepared.original)
    assert restored.joints == project.joints
    assert restored.estimate.joints == project.estimate.joints
    assert save_character(restored, "galaxy", path.parent) != path


def test_photo_survives_save_and_reopen(tmp_path):
    project = open_character(DRAWINGS / "sample_paper_photo.jpg", photo=True, auto=True)
    restored = load_character(save_character(project, "valley", tmp_path))
    assert restored.prepared.photo
    assert np.array_equal(restored.prepared.rgba, project.prepared.rgba)
    assert not list(tmp_path.glob("*.tmp"))


def test_saved_background_is_portable_and_only_selected_image_is_kept(tmp_path):
    source = tmp_path / "phông riêng.jpg"
    source.write_bytes((DRAWINGS / "sample_paper_photo.jpg").read_bytes())
    project = open_character()
    scene = load_background(source)
    project.backgrounds.append(scene)
    path = save_character(project, scene, tmp_path)
    source.unlink()
    saved = path.read_text(encoding="utf8")
    assert source.name not in saved
    assert np.array_equal(load_character(path).scene.bgr, scene.bgr)
    default = save_character(project, "valley", tmp_path)
    assert "background" not in json.loads(default.read_text(encoding="utf8"))


@pytest.mark.parametrize("bad", [None, "broken", "original"])
def test_custom_background_requires_valid_stage_sized_png(tmp_path, bad):
    path = save_character(open_character(), "valley", tmp_path)
    data = json.loads(path.read_text(encoding="utf8"))
    data["scene"] = "custom"
    if bad:
        data["background"] = data.get(bad, bad)
    path.write_text(json.dumps(data), encoding="utf8")
    with pytest.raises(ValueError, match="Tệp nhân vật"):
        load_character(path)


@pytest.mark.parametrize("field", ["joints", "original", "mask", "format", "scene", "part_edits"])
def test_invalid_save_is_rejected(tmp_path, field):
    path = save_character(open_character(), "valley", tmp_path)
    data = json.loads(path.read_text(encoding="utf8"))
    if field == "joints":
        data["joints"]["hip"] = [100000, 3]
    else:
        data[field] = "invalid"
    path.write_text(json.dumps(data), encoding="utf8")
    with pytest.raises(ValueError, match="Tệp nhân vật"):
        load_character(path)

def test_saved_character_with_obsolete_view_fields_opens_and_saves(tmp_path):
    project = open_character()
    path = save_character(project, "sunset", tmp_path)
    data = json.loads(path.read_text(encoding="utf8"))
    data.update(depth=True, yaw=-34)
    path.write_text(json.dumps(data), encoding="utf8")

    restored = load_character(path)
    assert restored.scene == "sunset"
    assert restored.joints == project.joints
    assert np.array_equal(restored.prepared.mask, project.prepared.mask)

    saved = json.loads(save_character(restored, restored.scene, tmp_path).read_text(encoding="utf8"))
    assert "depth" not in saved and "yaw" not in saved
