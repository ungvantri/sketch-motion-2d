"""Đo gợi ý khớp trên hình mẫu và kiểm tra MediaPipe mà không mở webcam."""

import argparse
import hashlib
import json
import math
import re
import urllib.request
from importlib.metadata import version
from pathlib import Path

import cv2
import numpy as np

from src.character.image_io import load_image, save_image
from src.character.mochi import MOCHI_JOINTS, mochi_parts
from src.character.preparation import prepare_image
from src.model_files import SHA256, read_model
from src.motion.webcam_tracking import LANDMARKS, PREVIEW_LANDMARKS, PoseDetector
from src.paths import DRAWINGS, MOCHI_IMAGE, OUTPUTS, RTMPOSE_MODEL, WEBCAM_MODEL
from src.rendering.compositor import render_character
from src.rigging.image_pose import estimate_joints
from src.rigging.mask_pose import REST_JOINTS
from src.rigging.skeleton import BONE_TABLE, Skeleton

REFERENCE = {
    "pose.jpg": "c8a830ed683c0276d713dd5aeda28f415f10cd6291972084a40d0d8b934ed62b",
    "pose_landmarks.pbtxt": "69c79cdf3964d7819776eab1172e47e70684139d72a6d7edcbdd62dbb2ca5527",
}


def drawings():
    for name in ("sample_character.png", "sample_paper_photo.jpg", "sample_pencil_photo.jpg"):
        yield name, prepare_image(load_image(DRAWINGS / name), photo=name.endswith(".jpg")), REST_JOINTS
    # Nhập như ảnh của người dùng. Bộ khớp vẽ sẵn chỉ dùng để đối chiếu.
    yield "mochi.png", prepare_image(load_image(MOCHI_IMAGE)), MOCHI_JOINTS
    skeleton = Skeleton(MOCHI_JOINTS)
    parts = mochi_parts(skeleton)
    for name, angles in (
        ("gap_tay", {"forearm_r": -90}),
        ("ha_mot_tay", {"forearm_l": 135}),
        ("cheo_hai_tay", {"upper_arm_l": 120, "forearm_l": 115, "upper_arm_r": 60, "forearm_r": 65}),
        ("ha_hai_tay", {k: 90 for k in ("upper_arm_l", "forearm_l", "upper_arm_r", "forearm_r")}),
    ):
        joints, deltas = skeleton.pose(angles)
        frame, _ = render_character(parts, skeleton, joints, deltas, np.full((500, 400, 3), 255, np.uint8))
        yield name, prepare_image(frame), joints


def distances(actual, expected):
    errors = {k: math.dist(actual[k], p) for k, p in expected.items()}
    return {
        "count": len(errors),
        "mean_px": round(sum(errors.values()) / len(errors), 2),
        "max_px": round(max(errors.values()), 2),
        "worst_joint": max(errors, key=errors.get),
        "errors_px": {k: round(v, 2) for k, v in errors.items()},
    }


def compare_drawings():
    results, panels = {}, []
    for name, prepared, expected in drawings():
        estimate = estimate_joints(prepared.drawing, prepared.mask)
        results[name] = {
            "method": estimate.method,
            "flagged": list(estimate.uncertain),
            **distances(estimate.joints, expected),
        }
        panel = prepared.drawing[..., :3].copy()
        panel[prepared.mask == 0] = (246, 248, 249)
        for _, a, b, *_ in BONE_TABLE:
            start, end = (tuple(map(round, estimate.joints[k])) for k in (a, b))
            cv2.line(panel, start, end, (30, 45, 48), 2, cv2.LINE_AA)
        for k, point in expected.items():
            cv2.circle(panel, tuple(map(round, point)), 6, (201, 105, 0), 2, cv2.LINE_AA)
            cv2.circle(panel, tuple(map(round, estimate.joints[k])), 4, (30, 73, 225), -1, cv2.LINE_AA)
        panels.append(panel)
    return results, np.vstack((np.hstack(panels[:4]), np.hstack(panels[4:])))


def _reference(name):
    url = "https://storage.googleapis.com/mediapipe-assets/" + name
    with urllib.request.urlopen(url, timeout=20) as response:
        data = response.read(1_000_000)
    if hashlib.sha256(data).hexdigest() != REFERENCE[name]:
        raise ValueError(f"Mẫu đối chiếu đã thay đổi: {name}")
    return data


def compare_person(detector):
    """Đối chiếu cùng quy ước ảnh gương với mẫu kiểm thử công khai của Google."""
    frame = cv2.imdecode(np.frombuffer(_reference("pose.jpg"), np.uint8), cv2.IMREAD_COLOR)
    text = _reference("pose_landmarks.pbtxt").decode()
    coords = re.findall(r"x:\s+(\S+)\s+y:\s+(\S+)", text)
    if len(coords) != 33 or frame is None:
        raise ValueError("Mẫu kiểm tra không hợp lệ.")
    h, w = frame.shape[:2]
    expected = {
        k: ((1 - float(coords[i][0])) * w, float(coords[i][1]) * h) for i, k in PREVIEW_LANDMARKS.items()
    }
    _, points = detector.detect(frame)
    actual = {k: (u * w, v * h) for k, ((u, v), confidence) in points.items() if confidence >= 0.5}
    if actual.keys() != expected.keys():
        raise ValueError(f"Thiếu mốc trên ảnh chuẩn: {sorted(expected.keys() - actual.keys())}")
    return {
        "size": [w, h],
        "preview": distances(actual, expected),
        "control": distances(actual, {k: expected[k] for k in LANDMARKS.values()}),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", action="store_true", help="Tải ảnh và tọa độ kiểm thử của Google")
    parser.add_argument("--out", type=Path, default=OUTPUTS / "pose_models")
    args = parser.parse_args()
    read_model(RTMPOSE_MODEL, RTMPOSE_MODEL.name)
    results, panels = compare_drawings()
    if results["mochi.png"]["method"] != "RTMPose":
        raise RuntimeError("Không chạy được RTMPose trên ảnh Mochi. Hãy kiểm tra ONNX Runtime.")
    report = {
        "sha256": SHA256,
        "versions": {name: version(name) for name in ("mediapipe", "onnxruntime", "numpy")},
        "drawings": results,
    }
    detector = PoseDetector(WEBCAM_MODEL)
    try:
        if args.reference:
            report["person"] = compare_person(detector)
        else:
            _, points = detector.detect(np.zeros((240, 320, 3), np.uint8))
            if points:
                raise RuntimeError("Phát hiện sai người trên ảnh trống.")
            report["empty_frame"] = "ok"
    finally:
        detector.close()
    args.out.mkdir(parents=True, exist_ok=True)
    save_image(args.out / "khop.png", panels)
    path = args.out / "sai_so.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    for name, entry in results.items():
        print(name, entry["method"], entry["mean_px"], "px")
    if "person" in report:
        print("MediaPipe", report["person"]["preview"]["mean_px"], "px")
    print(path)


if __name__ == "__main__":
    main()
