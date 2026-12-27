"""Phân biệt cánh tay áp sát áo và bàn tay che hông trên ảnh người."""

import logging
from functools import lru_cache

import cv2
import numpy as np

from src.model_files import read_model
from src.paths import CLOTHING_MODEL, PART_MODEL, SKIN_MODEL

logger = logging.getLogger(__name__)


@lru_cache(maxsize=2)
def _session(model):
    import onnxruntime as ort

    options = ort.SessionOptions()
    options.intra_op_num_threads = 3
    options.add_session_config_entry("session.intra_op.allow_spinning", "0")
    return ort.InferenceSession(
        read_model(model, model.name), options, providers=["CPUExecutionProvider"]
    )


@lru_cache(maxsize=1)
def _segmenter():
    from mediapipe.tasks.python import BaseOptions, vision

    weights = read_model(SKIN_MODEL, SKIN_MODEL.name)
    options = vision.ImageSegmenterOptions(
        base_options=BaseOptions(model_asset_buffer=weights), output_confidence_masks=True
    )
    return vision.ImageSegmenter.create_from_options(options)


def _skin(rgb):
    """Xác suất da ngoài khuôn mặt. Cần kết hợp với xương để không lấy nhầm chân."""
    import mediapipe as mp

    result = _segmenter().segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
    return result.confidence_masks[2].numpy_view().reshape(rgb.shape[:2]).copy()


@lru_cache(maxsize=1)
def _arm_scores(shape, pixels):
    """BodyPix MobileNet, bước 16. Chỉ tính lại khi đổi ảnh hoặc mặt nạ."""
    rgba = np.frombuffer(pixels, np.uint8).reshape(shape)
    mask = rgba[..., 3]
    x, y, w, h = cv2.boundingRect(np.uint8(mask >= 128))
    if min(w, h) < 12:
        return None
    scale = 449 / max(w, h)
    # Kích thước 16n+1 để tâm ô đầu và cuối trùng hai biên sau tích chập.
    width, height = (int(np.ceil(k * scale * 1.08 / 16)) * 16 + 1 for k in (w, h))
    dx, dy = (width - 1 - (2 * x + w) * scale) / 2, (height - 1 - (2 * y + h) * scale) / 2
    transform = np.float32([[scale, 0, dx], [0, scale, dy]])
    rgb = rgba[..., :3].copy()
    rgb[mask < 60] = 200
    crop = cv2.warpAffine(rgb, transform, (width, height), borderValue=(200,) * 3)
    tensor = cv2.dnn.blobFromImage(crop, 1 / 127.5, mean=(127.5,) * 3)
    scores = _session(PART_MODEL).run(None, {"image": tensor})[0][0]
    # 0..1 đầu, 2..9 hai đoạn tay, 10..11 bàn tay, 12..23 thân và chân.
    margin = scores[2:12].max(axis=0) - np.maximum(scores[:2].max(axis=0), scores[12:].max(axis=0))
    margin = cv2.warpAffine(
        margin, transform / 16, mask.shape[::-1], flags=cv2.WARP_INVERSE_MAP | cv2.INTER_LINEAR
    )
    skin = None
    if SKIN_MODEL.is_file():
        try:
            skin = _skin(rgb)
        except (ImportError, ValueError, RuntimeError, OSError, AttributeError) as exc:
            logger.warning("Không đọc được mô hình phân biệt da và vải: %s", exc)
    if hasattr(cv2, "ximgproc"):
        margin = cv2.ximgproc.guidedFilter(rgb, margin, max(2, round(h / 80)), 80.0)
        if skin is not None:
            skin = cv2.ximgproc.guidedFilter(rgb, skin, max(2, round(h / 70)), 60.0)
    return margin, skin


@lru_cache(maxsize=1)
def _clothing_scores(shape, pixels):
    """SCHP-LIP. Trả hai bản đồ chênh lệch điểm quần/váy và tay ở kích thước gốc."""
    rgba = np.frombuffer(pixels, np.uint8).reshape(shape)
    mask = rgba[..., 3]
    x, y, w, h = cv2.boundingRect(np.uint8(mask >= 128))
    if min(w, h) < 12:
        return None
    # Khung vuông 473 px, giữ tỷ lệ để không làm rộng tay áo. SCHP dùng BGR.
    scale = 462 / max(w, h)
    transform = np.float32([
        [scale, 0, 236 - (x + w / 2) * scale],
        [0, scale, 236 - (y + h / 2) * scale],
    ])
    bgr = cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGR)
    bgr[mask < 60] = 160
    image = cv2.warpAffine(bgr, transform, (473, 473), borderValue=(160,) * 3)
    image = image.astype(np.float32) / 255
    image -= (0.406, 0.456, 0.485)
    image /= (0.225, 0.224, 0.229)
    inputs = {"pixel_values": np.ascontiguousarray(image.transpose(2, 0, 1)[None])}
    scores = _session(CLOTHING_MODEL).run(["logits"], inputs)[0][0]
    # 6 đầm, 9 quần, 10 đồ liền, 12 chân váy, 3 găng, 14 và 15 da tay. Áo có thể gồm cả
    # tay áo nên không dùng nhãn áo làm vùng cấm cắt.
    lower = np.maximum.reduce([scores[9], scores[12], scores[6], scores[10]])
    hand = np.maximum.reduce([scores[3], scores[14], scores[15]])
    other = scores[[1, 2, 4, 5, 7, 8, 11, 13, 16, 17, 18, 19]].max(axis=0)
    margins = np.stack((lower - np.maximum(hand, other), hand - np.maximum(lower, other)), axis=2)
    result = cv2.warpAffine(
        margins, transform, mask.shape[::-1], flags=cv2.WARP_INVERSE_MAP | cv2.INTER_LINEAR
    )
    if hasattr(cv2, "ximgproc"):
        result = cv2.ximgproc.guidedFilter(bgr, result, max(2, round(h / 95)), 60.0)
    return result[..., 0], result[..., 1]


def hand_near_hip(shoulder, elbow, wrist):
    """Kể cả khuỷu chếch ra ngoài khi bàn tay chống lên hông."""
    sx, sy = shoulder
    ex, ey = elbow
    wx, wy = wrist
    if not sy < ey < wy:
        return False
    bent = (ex - sx) * (ex - wx) > 0 and abs(wx - sx) < 0.55 * abs(ex - sx)
    return abs(ex - sx) < (1.45 if bent else 1.0) * (ey - sy)


def separate_arms(rgba, rest, x, y, distance, arms):
    """Sửa đường cắt gần tay buông và đánh dấu vải cần giữ khi nối mảnh rời."""
    span = rest["shoulder_r"][0] - rest["shoulder_l"][0]
    if span < 20 or not PART_MODEL.is_file():
        return
    regions = []
    for side, sign in zip("lr", (-1, 1)):
        sx, sy = rest[f"shoulder_{side}"]
        ex, ey = rest[f"elbow_{side}"]
        wx, wy = rest[f"wrist_{side}"]
        if wy - sy <= 0.6 * span or not hand_near_hip((sx, sy), (ex, ey), (wx, wy)):
            continue
        if (wx - sx) * sign < -0.55 * span:
            continue
        # Tách theo đường giữa thân nghiêng, tránh kéo theo tay đối diện.
        mid = np.interp(y, [sy, rest["hip"][1]], [rest["neck"][0], rest["hip"][0]])
        # Giao cột giữa cho một bên. Nếu bỏ sót cột này khi hai bàn tay
        # chạm nhau, nó sẽ bị dùng làm mẫu vải để đắp lên toàn bộ hông.
        near = x < mid if side == "l" else x >= mid
        regions.append((near & (y > sy - 0.21 * span), side))
    if not regions:
        return
    try:
        scores = _arm_scores(rgba.shape, rgba.tobytes())
    except Exception as exc:  # noqa: BLE001 - ONNX Runtime có kiểu lỗi riêng theo bản cài đặt.
        logger.warning("Không đọc được BodyPix, dùng đường cắt theo màu: %s", exc)
        return
    if scores is None:
        return
    margin = scores[0][y, x]
    skin = scores[1][y, x] if scores[1] is not None else None
    clothing = None
    if CLOTHING_MODEL.is_file():
        try:
            clothing = _clothing_scores(rgba.shape, rgba.tobytes())
        except Exception as exc:  # noqa: BLE001 - ngoại lệ riêng của ONNX Runtime.
            logger.warning("Không phân biệt được quần áo bằng SCHP: %s", exc)
    if clothing is not None:
        lower, bare_arm = (plane[y, x] for plane in clothing)
    garment = np.zeros_like(arms)
    protected = np.zeros_like(arms)
    shoulder = np.zeros_like(arms)
    for region, side in regions:
        evidence = region & (distance < span * 0.18)
        waist = y > rest["hip"][1] - 0.72 * span
        if np.count_nonzero(evidence & (margin > -2)) < 0.025 * span**2:
            # Có thể khớp là dự đoán cho tay khuất sau lưng. Không khoét
            # cả mảng váy ở vị trí cổ tay khi thấy rõ vải trên trục xương.
            if np.count_nonzero(evidence & (margin < -5)) > 0.12 * span**2:
                garment |= region & (margin < -3)
                arms[garment] = False
                if clothing is not None:
                    protected |= region & waist & (margin < -3) & (lower > 0.5)
            continue
        wx, wy = rest[f"wrist_{side}"]
        ex, ey = rest[f"elbow_{side}"]
        hand = np.hypot(x - wx, y - wy) < min(0.64 * span, 0.84 * np.hypot(wx - ex, wy - ey))
        arm = (margin > -1.45) & ((distance <= 0.30 * span) | hand)
        arm |= (distance < span * 0.08) & (margin > -5)
        if skin is not None:
            palm = np.hypot(x - wx, y - wy) < span * 0.16
            bare = np.count_nonzero(palm & (skin > 0.42)) > 0.01 * span**2
            if bare:
                arm &= ~hand | (y < wy - 0.05 * span) | (skin > 0.22) | (margin > 3)
            reach = (distance < span * 0.23) | hand
            arm |= reach & (skin > 0.38) & (margin > -4.5)
            arm |= (distance < span * 0.14) & (skin > 0.52)
            if clothing is not None:
                arm |= reach & (skin > 0.38) & (bare_arm > 1.0)
                sx, sy = rest[f"shoulder_{side}"]
                cap = (np.hypot(x - sx, y - sy) < 0.3 * span) & region
                cap &= (skin > 0.5) & (bare_arm > 2.0)
                shoulder |= cap
                arm |= cap
        # Vòng tay hoặc cổ tay áo có thể ngắt vùng da thành hai phần.
        # Khép khe nhỏ dọc cổ tay trước khi lọc các mảnh rời.
        radius = max(1, round(span * 0.05))
        bridge = np.zeros(rgba.shape[:2], np.uint8)
        bridge[y, x] = arm & region
        closed = cv2.morphologyEx(bridge, cv2.MORPH_CLOSE, np.ones((2 * radius + 1, 3), np.uint8))
        arm |= (closed[y, x] > 0) & (np.abs(y - wy) < span * 0.22)
        if clothing is not None:
            fabric = waist & (lower > -1.2)
            if skin is not None:
                fabric &= (skin < 0.20) | ((skin < 0.28) & (lower > 1.5))
                # Tay trần buông dọc chân váy hoặc luồn vào túi.
                exposed = evidence & (y > ey) & (y < wy) & (skin > 0.52)
                if np.count_nonzero(exposed) > 0.04 * span**2:
                    fabric |= (y > ey) & (skin < 0.18) & (bare_arm < -1.0) & (margin < 2)
                fabric |= hand & (y > wy + 0.05 * span) & (skin < 0.12) & (bare_arm < -3)
                # Giữ lòng bàn tay nằm trên hướng kéo dài của cẳng tay.
                length = max(1.0, np.hypot(wx - ex, wy - ey))
                axis = np.abs((x - wx) * (wy - ey) - (y - wy) * (wx - ex)) / length
                palm = hand & (y >= wy) & (axis < span * 0.11)
                fabric &= ~(palm & (margin > -0.5) & ((skin > 0.12) | (bare_arm > -1)))
                # Tránh nhầm tay áo của đầm với phần chân váy.
                fabric &= ~((distance < 0.07 * span) & (margin > 2.0) & (y < wy))
            protected |= region & fabric
        arms[region] = arm[region]
        garment |= region & ~arm & (margin < -2.5)
    return garment, protected, shoulder
