"""Kiểm tra suy luận, quy ước trái phải, nguồn dự phòng và xuất khớp."""

import json
from types import SimpleNamespace

import cv2
import numpy as np
import pytest

from src.character.background_removal import character_mask
from src.character.preparation import prepare_image
from src.rigging import image_pose as pose
from src.rigging.mask_pose import REST_JOINTS
from tools.sample_drawings import draw_character


def test_light_colored_edges_on_white_paper():
    image = np.full((100, 100, 3), 255, np.uint8)
    image[15:80, 20:50] = (20, 20, 20)
    image[20:60, 50:75] = (90, 210, 255)
    mask = character_mask(image)
    assert mask[40, 60] == 255 and mask[40, 90] == 0


def test_decode_simcc_maps_coordinates_back_to_original():
    class Session:
        def get_inputs(self):
            return [SimpleNamespace(name="img")]

        def run(self, _, feed):
            assert feed["img"].shape == (1, 3, 256, 192)
            assert feed["img"].dtype == np.float32
            x = np.zeros((1, 17, 384))
            y = np.zeros((1, 17, 512))
            x[:, :, 192], y[:, :, 256] = 0.75, 0.6
            return x, y

    result, scores = pose._predict(Session(), draw_character(), (10, 20, 280, 360))
    assert np.allclose(result, (150, 200)) and np.allclose(scores, 0.6)


def test_estimate_swaps_body_sides_flags_wrist_and_exports_edits(monkeypatch, tmp_path):
    p = prepare_image(draw_character())
    points = np.zeros((17, 2))
    # Các cặp COCO đi theo bên cơ thể người, đối diện với phía trên ảnh.
    points[5:] = [REST_JOINTS[f"{limb}_{side}"] for limb in pose.LIMBS for side in "rl"]
    scores = np.ones(17)
    scores[10] = 0.2
    model = tmp_path / "model.onnx"
    model.touch()
    monkeypatch.setattr(pose, "_session", lambda _: None)
    monkeypatch.setattr(pose, "_predict", lambda *args: (points, scores))
    est = pose.estimate_joints(p.drawing, p.mask, model)
    assert est.method == "RTMPose" and est.joints.keys() == REST_JOINTS.keys()
    assert est.uncertain == ("wrist_l",)
    assert est.joints["elbow_l"] == REST_JOINTS["elbow_l"]
    assert np.allclose(est.joints["hip"], (200, 300))
    assert est.joints["head_top"][1] < est.joints["neck"][1]
    edited = {**est.joints, "wrist_l": (53, 185)}
    p.export(tmp_path, edited, (800, 600), estimate=est)
    meta = json.loads((tmp_path / "character_transform.json").read_text("utf8"))
    assert meta["joint_estimation"] == {
        "method": "RTMPose",
        "initial_uncertain": ["wrist_l"],
        "edited": ["wrist_l"],
    }


def test_missing_weights_fall_back_without_download(tmp_path):
    p = prepare_image(draw_character())
    est = pose.estimate_joints(p.drawing, p.mask, tmp_path / "missing.onnx")
    assert est.method == "Mặt nạ" and est.joints.keys() == REST_JOINTS.keys()
    assert "Chưa tải" in est.note


def test_low_confidence_falls_back_to_editable_template(monkeypatch, tmp_path):
    model = tmp_path / "empty.onnx"
    model.touch()
    p = prepare_image(draw_character())
    p.mask[:] = 0
    p.mask[40:400, 30:380] = 255
    monkeypatch.setattr(pose, "_session", lambda _: None)
    monkeypatch.setattr(pose, "_predict", lambda *args: (np.zeros((17, 2)), np.zeros(17)))
    est = pose.estimate_joints(p.drawing, p.mask, model)
    assert est.method == "Khung mẫu" and est.joints.keys() == REST_JOINTS.keys()
    assert all(p.mask[int(y), int(x)] for x, y in est.joints.values())


@pytest.mark.skipif(not pose.MODEL.is_file(), reason="Chạy python -m tools.download_models để thử ONNX")
def test_installed_rtmpose_runs_locally():
    p = prepare_image(draw_character())
    points, quality = pose._predict(pose._session(pose.MODEL), p.drawing, cv2.boundingRect(p.mask))
    assert points.shape == (17, 2) and quality.shape == (17,)
    assert np.isfinite(points).all() and np.isfinite(quality).all()
