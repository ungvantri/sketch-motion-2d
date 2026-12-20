"""Ước lượng khớp trên một nhân vật, chạy ONNX cục bộ trên CPU."""

import logging
from dataclasses import dataclass
from functools import lru_cache

import cv2
import numpy as np

from src.paths import ASSETS
from src.rigging.auto_joints import suggest_joints
from src.samples import REST_JOINTS

MODEL = ASSETS / "models" / "rtmpose-m.onnx"
logger = logging.getLogger(__name__)
# COCO có 17 điểm. Đổi hai bên theo vị trí vai trên ảnh để khớp quy ước bộ xương.
LIMBS = ("shoulder", "elbow", "wrist", "hip", "knee", "ankle")


@dataclass
class JointEstimate:
    joints: dict
    method: str
    note: str
    uncertain: tuple = ()


@lru_cache(maxsize=1)
def _session(model):
    import onnxruntime as ort

    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    return ort.InferenceSession(str(model), sess_options=options, providers=["CPUExecutionProvider"])


def _predict(session, bgr, box):
    """Chuẩn hóa theo pipeline RTMPose-m. Giải mã hai trục SimCC về pixel ảnh làm việc."""
    x, y, w, h = box
    scale = min(192 / w, 256 / h) / 1.25
    offset = np.array([96 - (x + w / 2) * scale, 128 - (y + h / 2) * scale])
    matrix = np.column_stack((np.eye(2) * scale, offset))
    crop = cv2.warpAffine(bgr, matrix, (192, 256), borderValue=(255, 255, 255))
    rgb = crop[:, :, ::-1].astype(np.float32)
    rgb -= (123.675, 116.28, 103.53)
    rgb /= (58.395, 57.12, 57.375)
    feed = {session.get_inputs()[0].name: rgb.transpose(2, 0, 1)[None]}
    ax, ay = session.run(None, feed)
    coords = np.column_stack((ax[0].argmax(1), ay[0].argmax(1))) / 2
    scores = np.minimum(ax[0].max(1), ay[0].max(1))
    return (coords - offset) / scale, scores


def _large_head(mask, box):
    """Tìm eo cổ dưới phần đầu lớn của tranh chibi bằng bề rộng từng hàng."""
    x, y, w, h = box
    if h < 80:
        return None
    widths = np.count_nonzero(mask[y : y + h, x : x + w], axis=1)
    left, right = int(0.30 * h), int(0.58 * h)
    neck = left + np.argmin(widths[left:right])
    # Một dải tay dang ngang cũng có thể là hàng rộng nhất trên ảnh.
    # Dùng trung vị phần trên để tránh nhầm dải này với đầu.
    if (
        np.median(widths[:left]) < 0.60 * w
        or widths[neck] < 0.12 * w
        or widths[neck] > 0.67 * w
        or widths[neck:].max() < 1.25 * widths[neck]
    ):
        return None
    return int(y + neck)


def _pose_inputs(drawing, mask, box):
    """Thu nhỏ riêng đầu trên bản phân tích nếu cần. Tọa độ thân và ảnh gốc giữ nguyên."""
    bgr = drawing[..., :3].copy()
    bgr[mask == 0] = 255
    x, y, w, h = box
    neck = _large_head(mask, box)
    if neck is not None:
        center = int(np.mean(np.flatnonzero(mask[neck])))
        for ratio in (0.35, 0.29):
            head_h = round((y + h - neck) * ratio)
            head_w = round(head_h * w / (neck - y))
            x0 = center - head_w // 2
            if x0 < 0 or x0 + head_w > mask.shape[1] or head_h >= neck - y:
                continue
            probe = bgr.copy()
            probe[:neck] = 255
            probe[neck - head_h : neck, x0 : x0 + head_w] = cv2.resize(
                bgr[y:neck, x : x + w], (head_w, head_h), interpolation=cv2.INTER_AREA
            )
            bounds = cv2.boundingRect((probe.min(axis=2) < 205).astype(np.uint8))
            if bounds[2] and bounds[3]:
                yield probe, bounds, neck
    yield bgr, box, neck


def _assemble(points, scores, mask, box, neck):
    _, y, w, h = box
    if (
        not np.isfinite(points).all()
        or not np.isfinite(scores).all()
        or np.mean(scores[5:]) < 0.24
        or np.min(scores[[5, 6, 11, 12]]) < 0.15
    ):
        return None
    shoulders, hips = points[5:7], points[11:13]
    center = shoulders.mean(axis=0)
    root = hips.mean(axis=0)
    if (
        abs(shoulders[0, 0] - shoulders[1, 0]) < 0.08 * w
        or root[1] - center[1] < h * 0.12
        or points[15:17, 1].mean() < root[1] + 0.12 * h
        or (neck is not None and center[1] < neck - h * 0.04)
    ):
        return None
    # Không lấy tai làm cổ tay. Điểm lệch xa khỏi vùng nhân vật bị loại.
    ys, xs = np.nonzero(mask)
    result = {}
    uncertain = []
    order = np.argsort(shoulders[:, 0])
    for i, name in enumerate(LIMBS):
        for side, idx in zip(("l", "r"), order):
            k = 5 + 2 * i + idx
            px, py = points[k]
            key = f"{name}_{side}"
            if not (0 <= px < mask.shape[1] and 0 <= py < mask.shape[0] and mask[int(py), int(px)]):
                d = np.square(xs - px) + np.square(ys - py)
                nearest = d.argmin()
                if d[nearest] > (0.12 * h) ** 2:
                    return None
                px, py = xs[nearest], ys[nearest]
                uncertain.append(key)
            elif scores[k] < 0.32:
                uncertain.append(key)
            result[key] = (float(px), float(py))
    result["hip"] = tuple(np.mean([result["hip_l"], result["hip_r"]], axis=0))
    ny = float(neck if neck is not None else max(y + 3, center[1] - h * 0.045))
    result["neck"] = (float(center[0]), ny)
    if not 0 <= center[0] < mask.shape[1]:
        return None
    column = np.flatnonzero(mask[: int(ny), int(center[0])])
    top = int(column[0]) if len(column) else y
    result["head_top"] = (float(center[0]), float(min(top + 2, ny - 2)))
    for a, b in (("shoulder", "elbow"), ("elbow", "wrist"), ("hip", "knee"), ("knee", "ankle")):
        for side in ("l", "r"):
            if np.linalg.norm(np.subtract(result[a + "_" + side], result[b + "_" + side])) < h * 0.025:
                return None
    return JointEstimate(result, "RTMPose", "Đã nhận diện khung xương", tuple(uncertain))


def estimate_joints(drawing, mask, model=MODEL):
    """Kết quả luôn cho biết cách ước lượng. Không mở webcam hay gửi ảnh ra ngoài."""
    x, y, w, h = box = cv2.boundingRect(mask)
    if not w:
        raise ValueError("Mặt nạ trống. Hãy tô vùng nhân vật.")
    reason = "Chưa tải mô hình"
    if min(w, h) < 2:
        raise ValueError("Vùng nhân vật quá nhỏ để dựng xương.")
    if model.is_file():
        try:
            session = _session(model)
            reason = "AI chưa nhận rõ tư thế"
            for probe, bounds, neck in _pose_inputs(drawing, mask, box):
                points, scores = _predict(session, probe, bounds)
                result = _assemble(points, scores, mask, box, neck)
                if result:
                    return result
        except Exception as exc:  # noqa: BLE001 - ONNX Runtime dùng các lớp lỗi riêng khi thiếu DLL hoặc sai tệp.
            logger.warning("Không thể chạy RTMPose: %s", exc)
            reason = "Không mở được mô hình"
    try:
        return JointEstimate(suggest_joints(mask), "Mặt nạ", reason)
    except ValueError:
        joints = {
            key: (x + (px - 45) * (w - 1) / 310, y + (py - 95) * (h - 1) / 357)
            for key, (px, py) in REST_JOINTS.items()
        }
        return JointEstimate(joints, "Khung mẫu", reason)
