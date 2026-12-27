"""Ước lượng khớp trên một nhân vật, chạy ONNX cục bộ trên CPU."""

import logging
from dataclasses import dataclass
from functools import lru_cache

import cv2
import numpy as np

from src.model_files import read_model
from src.paths import RTMPOSE_MODEL
from src.rigging.mask_pose import face_outline, fit_template, suggest_joints

MODEL = RTMPOSE_MODEL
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
    data = read_model(model, RTMPOSE_MODEL.name)
    return ort.InferenceSession(data, sess_options=options, providers=["CPUExecutionProvider"])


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
    """Tìm eo cổ trước dải tay. Không lấy eo bụng hoặc bàn tay làm cổ."""
    x, y, w, h = box
    if h < 80:
        return None
    on = mask[y : y + h, x : x + w] > 0
    start, end = int(0.30 * h), int(0.50 * h)
    head = on[:start]
    width = np.median(head.sum(axis=1))
    if width < max(0.48 * w, 0.32 * h):
        return None
    # Lấy tâm từ đầu vì một cánh tay giơ lên có thể làm lệch tâm hộp bao.
    rows = head[head.sum(axis=1) >= width]
    center = int(np.median((rows.argmax(1) + w - rows[:, ::-1].argmax(1)) / 2))
    # Chỉ đếm dải liền mạch chứa đường giữa. Loại găng tay tách rời ở hai mép.
    widths = np.logical_and.accumulate(on[:, center:], axis=1).sum(1)
    widths += np.logical_and.accumulate(on[:, :center][:, ::-1], axis=1).sum(1)
    neck = start + int(np.argmin(widths[start:end]))
    if not 0.12 * w <= widths[neck] <= 0.95 * width or widths[neck:].max() < 1.15 * widths[neck]:
        return None
    return y + neck, x + center


def _pose_inputs(drawing, mask, box):
    """Thu nhỏ riêng đầu trên bản phân tích nếu cần. Tọa độ thân và ảnh gốc giữ nguyên."""
    bgr = drawing[..., :3].copy()
    bgr[mask == 0] = 255
    x, y, w, h = box
    head = _large_head(mask, box)
    if head is not None:
        neck, center = head
        for cut, ratio in ((neck, 0.35), (neck, 0.43), (neck - round(0.03 * h), 0.43)):
            head_h = round((y + h - cut) * ratio)
            head_w = round(head_h * w / (cut - y))
            x0 = center - head_w // 2
            if x0 < 0 or x0 + head_w > mask.shape[1] or head_h >= cut - y:
                continue
            probe = bgr.copy()
            probe[:cut] = 255
            probe[cut - head_h : cut, x0 : x0 + head_w] = cv2.resize(
                bgr[y:cut, x : x + w], (head_w, head_h), interpolation=cv2.INTER_AREA
            )
            bounds = cv2.boundingRect((probe.min(axis=2) < 205).astype(np.uint8))
            if bounds[2] and bounds[3]:
                yield probe, bounds, neck
    yield bgr, box, None


def _swapped_limbs(points):
    """Hai gối nằm trên hông và cả hai chi dọc đều bị gắn vào bên đối diện."""
    shoulders, elbows, wrists = points[5:7], points[7:9], points[9:11]
    hips, knees, ankles = points[11:13], points[13:15], points[15:17]
    if not np.all(knees[:, 1] < hips[:, 1]):
        return False
    if not (np.all(shoulders[:, 1] < elbows[:, 1]) and np.all(elbows[:, 1] < wrists[:, 1])):
        return False
    # Chỉ sửa khi cả hai điểm sau đổi đều nằm dưới khớp gốc cùng bên.
    for origins, ends in ((shoulders, elbows), (shoulders, wrists), (hips, ankles)):
        width = abs(origins[0, 0] - origins[1, 0])
        if width < 1 or np.any(np.abs(ends[::-1, 0] - origins[:, 0]) > 0.25 * width):
            return False
    return True


def _center_joint(mask, start, joint, end):
    """Chỉnh ngang khuỷu hoặc gối RTMPose khi chi gần thẳng và rõ hai mép."""
    point = np.asarray(joint, float)
    upper, lower = point - start, end - point
    lengths = np.linalg.norm([upper, lower], axis=1)
    length = min(lengths)
    if length < 12 or upper @ lower < 0.75 * np.prod(lengths):
        return joint
    axis = upper / lengths[0] + lower / lengths[1]
    axis /= np.linalg.norm(axis)
    normal = np.array([-axis[1], axis[0]])
    # Năm lát vuông góc với chi. Đo từ trục ra hai phía tới khe đầu tiên.
    centers = point + np.linspace(-0.1, 0.1, 5)[:, None] * length * axis
    steps = np.arange(round(length * 0.4) + 1)
    rays = np.stack((-steps, steps))
    coords = centers[:, None, None, :] + rays[..., None] * normal
    x, y = np.moveaxis(np.rint(coords).astype(int), -1, 0)
    h, w = mask.shape
    inside = (x >= 0) & (x < w) & (y >= 0) & (y < h)
    if not inside.all():
        return joint
    solid = mask[y, x] > 127
    extent = np.logical_and.accumulate(solid, axis=2).sum(axis=2) - 1
    width = 1 + extent.sum(axis=1)
    shift = (extent[:, 1] - extent[:, 0]) * 0.5
    offset = np.median(shift)
    # Không kéo tâm về phía thân, ống quần rộng hoặc một cạnh bị che.
    if (
        extent.min() < 1
        or extent.max() == steps[-1]
        or width.max() > 0.60 * length
        or np.ptp(shift) > max(2, 0.08 * length)
        or not 1 <= abs(offset) <= 0.12 * length
    ):
        return joint
    return tuple(map(float, point + offset * normal))


def _assemble(points, scores, mask, box, neck, *, photo=False):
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
    # Người quay nghiêng hoặc co chân có vai gần nhau và cổ chân ở cao.
    # Chỉ nới giới hạn khi cả vai và hông đều được nhận diện rõ.
    side_view = photo and scores[[5, 6, 11, 12]].min() >= 0.32
    if (
        abs(shoulders[0, 0] - shoulders[1, 0]) < (0.025 if side_view else 0.08) * w
        or root[1] - center[1] < h * (0.08 if side_view else 0.12)
        or points[15:17, 1].mean() < root[1] + (0.025 if side_view else 0.12) * h
        or (neck is not None and center[1] < neck - h * 0.04)
    ):
        return None
    if _swapped_limbs(points):
        order = [*range(7), 8, 7, 10, 9, 11, 12, 14, 13, 16, 15]
        points, scores = points[order], scores[order]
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
            # Với chân đứng thẳng, mô hình đôi khi đặt gối lên tay áo.
            # Chỉ nội suy khi hai đầu mút đáng tin và đánh dấu để người vẽ kiểm tra.
            if name == "knee":
                hip, ankle = points[k - 2], points[k + 2]
                leg_h = ankle[1] - hip[1]
                if (
                    leg_h > 0.15 * h
                    and abs(ankle[0] - hip[0]) < 0.35 * leg_h
                    and min(scores[k - 2], scores[k + 2]) >= 0.15
                    and not hip[1] + 0.12 * leg_h < py < ankle[1] - 0.12 * leg_h
                ):
                    px, py = (hip + ankle) / 2
                    uncertain.append(key)
            if not (0 <= px < mask.shape[1] and 0 <= py < mask.shape[0] and mask[int(py), int(px)]):
                d = np.square(xs - px) + np.square(ys - py)
                nearest = d.argmin()
                if d[nearest] > ((0.17 if side_view else 0.12) * h) ** 2:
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
            start = result[f"{a}_{side}"]
            end = result[f"{b}_{side}"]
            if np.linalg.norm(np.subtract(start, end)) < h * (0.015 if side_view else 0.025):
                return None
    for side in ("l", "r"):
        for a, pivot, b in (("shoulder", "elbow", "wrist"), ("hip", "knee", "ankle")):
            key = f"{pivot}_{side}"
            if not any(f"{k}_{side}" in uncertain for k in (a, pivot, b)):
                result[key] = _center_joint(
                    mask, result[f"{a}_{side}"], result[key], result[f"{b}_{side}"]
                )
        upper = np.linalg.norm(np.subtract(result[f"shoulder_{side}"], result[f"elbow_{side}"]))
        forearm = np.linalg.norm(np.subtract(result[f"elbow_{side}"], result[f"wrist_{side}"]))
        if max(upper, forearm) > 3 * min(upper, forearm):
            if not side_view or max(upper, forearm) > 5 * min(upper, forearm):
                return None
            uncertain.extend((f"elbow_{side}", f"wrist_{side}"))
    return JointEstimate(result, "RTMPose", "Đã nhận diện khung xương", tuple(dict.fromkeys(uncertain)))


def _align_cartoon(result, drawing, mask, box):
    """Nếu hai tay sát má làm mô hình đặt cổ lên mặt, bám cằm và hai mép áo."""
    j = result.joints
    _, top, _, height = box
    if min(j["wrist_l"][1], j["wrist_r"][1]) >= j["neck"][1]:
        return
    outline = face_outline(drawing, mask)
    if outline is None:
        return
    (cx, chin), _ = outline
    if not j["neck"][1] + 0.05 * height < chin < j["hip"][1]:
        return
    y = min(len(mask) - 1, chin + round(0.11 * height))
    if not mask[y, cx]:
        return
    left = cx - np.logical_and.accumulate(mask[y, :cx][::-1]).sum()
    right = cx + np.logical_and.accumulate(mask[y, cx:]).sum()
    if not 0.12 * height < right - left < 0.34 * height:
        return
    j["neck"] = (cx, chin)
    j["head_top"] = (cx, max(top, j["head_top"][1]))
    gaps = np.flatnonzero(mask[y:, cx] == 0)
    if gaps.size:
        waist = y + gaps[0] - 0.09 * height
        if j["hip"][1] < waist < min(j["knee_l"][1], j["knee_r"][1]):
            for key in ("hip_l", "hip_r", "hip"):
                j[key] = (j[key][0], waist)
    for side, edge in (("l", left), ("r", right)):
        j[f"shoulder_{side}"] = (edge, chin + 0.025 * height)


def _check_spread(result, mask, box):
    """Đối chiếu với đường nét khi cả hai cổ tay bị đặt trong thân."""
    width = box[2]
    j = result.joints
    if not all(f"wrist_{side}" in result.uncertain for side in "lr"):
        return result
    if abs(j["wrist_r"][0] - j["wrist_l"][0]) >= 0.45 * width:
        return result
    try:
        alternate = suggest_joints(mask)
    except ValueError:
        return result
    for side, sign in zip("lr", (-1, 1)):
        shoulder, elbow, wrist = (
            alternate[f"{name}_{side}"] for name in ("shoulder", "elbow", "wrist")
        )
        if sign * (wrist[0] - shoulder[0]) < 0.22 * width:
            return result
        # Loại trường hợp hộp bao rộng do tóc, váy hoặc đạo cụ rời.
        for a, b in ((shoulder, elbow), (elbow, wrist)):
            x, y = np.rint(np.linspace(a, b, 24)).astype(int).T
            if x.min() < 0 or x.max() >= mask.shape[1] or y.min() < 0 or y.max() >= mask.shape[0]:
                return result
            if np.count_nonzero(mask[y, x]) < 21:
                return result
    return JointEstimate(alternate, "Mặt nạ", "Đã dò hai tay dang theo nét vẽ")


def estimate_joints(drawing, mask, model=MODEL):
    """Kết quả luôn cho biết cách ước lượng. Không mở webcam hay gửi ảnh ra ngoài."""
    soft = np.any((mask > 0) & (mask < 255))
    if soft and np.any(mask >= 96):
        # Mép tóc hoặc bóng mờ không quyết định hộp bao và tâm khớp.
        mask = cv2.compare(mask, 96, cv2.CMP_GE)
    _, _, w, h = box = cv2.boundingRect(mask)
    if not w:
        raise ValueError("Mặt nạ trống. Hãy tô vùng nhân vật.")
    if min(w, h) < 2:
        raise ValueError("Vùng nhân vật quá nhỏ để dựng xương.")
    result = _estimate(drawing, mask, model, box, soft)
    # Bóng trên giấy có thể làm tâm đầu và bề ngang thân lệch nhau.
    # Không chuyển khớp ngoài khung sang bước kiểm tra xương hay trình sửa.
    if all(0 <= x < mask.shape[1] and 0 <= y < mask.shape[0] for x, y in result.joints.values()):
        return result
    template = fit_template(box)
    return JointEstimate(template, "Khung mẫu", "Kiểm tra mặt nạ và khớp vai", tuple(template))


def _estimate(drawing, mask, model, box, soft):
    reason = "Chưa tải mô hình"
    if model.is_file():
        try:
            session = _session(model)
            reason = "Chưa nhận rõ tư thế"
            candidate = None
            for probe, bounds, neck in _pose_inputs(drawing, mask, box):
                points, scores = _predict(session, probe, bounds)
                result = _assemble(points, scores, mask, box, neck, photo=soft)
                if result:
                    if not soft or len(result.uncertain) < 2:
                        if not soft:
                            _align_cartoon(result, drawing, mask, box)
                            return _check_spread(result, mask, box)
                        return result
                    candidate = result
                    break
            if soft:
                # Nếu tách nền làm mất dấu cổ tay, thử lại trên ảnh màu.
                # Mọi điểm vẫn phải qua kiểm tra hình học và mặt nạ cũ.
                points, scores = _predict(session, drawing[..., :3], box)
                raw = _assemble(points, scores, mask, box, None, photo=True)
                if raw and (not candidate or len(raw.uncertain) < len(candidate.uncertain)):
                    return raw
                if candidate:
                    return candidate
        except Exception as exc:  # noqa: BLE001 - ONNX Runtime dùng các lớp lỗi riêng khi thiếu DLL hoặc sai tệp.
            logger.warning("Không thể chạy RTMPose: %s", exc)
            reason = "Không mở được mô hình"
    try:
        outline = None if soft else face_outline(drawing, mask)
        joints = suggest_joints(mask, chin=outline[0][1] if outline else None)
        return JointEstimate(joints, "Mặt nạ", reason, tuple(joints) if soft else ())
    except ValueError:
        template = fit_template(box)
        return JointEstimate(template, "Khung mẫu", "Hãy chỉnh khớp theo hình vẽ", tuple(template))
