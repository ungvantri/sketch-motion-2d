"""Tách một chủ thể bằng BiRefNet và định vị người ngay trên máy."""

import logging
from functools import lru_cache

import cv2
import numpy as np

from src.character.background_removal import white_canvas
from src.model_files import read_model
from src.paths import DETAIL_MODEL, SUBJECT_MODEL, WEBCAM_MODEL

logger = logging.getLogger(__name__)


class SubjectError(ValueError):
    """Không có kết quả đủ tin cậy để thay mặt nạ hiện tại."""


def needs_subject(image, mask, *, paper=False):
    """Xét vùng nội dung trước lọc. Bỏ qua PNG đã có alpha và nền giấy sáng."""
    if min(mask.shape) < 48 or (image.shape[2] == 4 and np.any(image[..., 3] < 255)):
        return False
    if paper and 0.04 < cv2.countNonZero(mask) / mask.size < 0.65:
        # Với ảnh chụp giấy, ưu tiên nét liền trên giấy. Mô hình ảnh người
        # dễ xóa phần mặt, áo trắng và bàn tay chỉ có viền mực.
        _, _, stats, _ = cv2.connectedComponentsWithStats(mask)
        largest = stats[1:, cv2.CC_STAT_AREA].max()
        chroma = np.ptp(image[::4, ::4, :3], axis=2)
        if largest >= 0.9 * cv2.countNonZero(mask) and np.median(chroma) < 32:
            return False
    color = image[..., :3]
    edges = np.concatenate((color[0], color[-1], color[:, 0], color[:, -1]))
    median = np.median(edges, axis=0)
    spread = np.percentile(np.abs(edges - median).max(axis=1), 85)
    # Nhiều ảnh chụp có khung trắng, nền xám hoặc ít màu ở bốn cạnh.
    # Phân biệt kết cấu bên trong ảnh với các mảng màu phẳng trên giấy.
    edge_ratio = cv2.countNonZero(cv2.Canny(color, 70, 150)) / mask.size
    if edge_ratio > 0.055:
        colors = color[::4, ::4].reshape(-1, 3) // 16
        if len(np.unique(colors, axis=0)) > 64 or spread > 24:
            return True
    # Ảnh người chụp trước tường trơn vẫn có nhiều sắc độ và chi tiết
    # nhỏ trên quần áo. Otsu dễ xóa luôn áo sáng màu hoặc bàn tay.
    if not paper and edge_ratio > 0.012:
        residual = cv2.absdiff(color, cv2.GaussianBlur(color, (5, 5), 1)).max(axis=2)
        texture = np.mean((residual > 3) & (residual <= 30))
        if 0.04 < texture < 0.48:
            colors = color[::4, ::4].reshape(-1, 3) // 16
            # Ảnh áo trắng trên phông sáng có ít màu dù vẫn thấy rõ
            # nếp gấp và đường viền. Chỉ hạ ngưỡng khi đủ cả hai dấu hiệu.
            minimum = 96 if texture >= 0.08 and edge_ratio >= 0.025 else 128
            if len(np.unique(colors, axis=0)) >= minimum:
                return True
    if spread <= 24:
        return False
    # Nền cảnh vật thường có nhiều màu ở mép. Otsu cũng dễ giữ nguyên cả
    # khung khi hậu cảnh tối hoặc có nhiều vùng cách nhau.
    coverage = cv2.countNonZero(mask) / mask.size
    chroma = np.percentile(np.ptp(edges, axis=1), 85)
    return coverage > 0.78 or coverage < 0.01 or median.max() < 150 or chroma > 36


@lru_cache(maxsize=2)
def _session(path):
    import onnxruntime as ort

    options = ort.SessionOptions()
    options.intra_op_num_threads = 5 if path == DETAIL_MODEL else 3
    options.add_session_config_entry("session.intra_op.allow_spinning", "0")
    options.enable_cpu_mem_arena = False
    data = read_model(path, DETAIL_MODEL.name if path == DETAIL_MODEL else SUBJECT_MODEL.name)
    return ort.InferenceSession(data, options, providers=["CPUExecutionProvider"])


def _predict(session, bgr):
    """BGR uint8 → RGB chuẩn hóa NCHW 1 × 3 × 320 × 320. Lấy bản đồ hợp nhất."""
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    pixels = cv2.resize(rgb, (320, 320), interpolation=cv2.INTER_LANCZOS4).astype(
        np.float32
    )
    pixels /= max(1, pixels.max())
    pixels -= (0.485, 0.456, 0.406)
    pixels /= (0.229, 0.224, 0.225)
    tensor = np.ascontiguousarray(pixels.transpose(2, 0, 1)[None])
    output = session.run(None, {session.get_inputs()[0].name: tensor})[0][0, 0]
    return cv2.resize(output, bgr.shape[1::-1], interpolation=cv2.INTER_LINEAR)


def _main_region(probability, image):
    """Lọc bám cạnh ảnh gốc, giữ thành phần liên thông lớn nhất của một nhân vật."""
    if not np.isfinite(probability).all() or probability.max() < 0.65:
        raise SubjectError("Chưa thấy chủ thể rõ. Hãy chọn ảnh có nhân vật lớn hơn.")
    if hasattr(cv2, "ximgproc"):
        probability = cv2.ximgproc.guidedFilter(image[..., :3], probability, 4, 120.0)
    mask = (probability >= 0.48).astype(np.uint8)
    if image.shape[2] == 4:
        mask[image[..., 3] == 0] = 0
    count, labels, stats, _ = cv2.connectedComponentsWithStats(mask)
    if count > 1:
        main = 1 + int(stats[1:, cv2.CC_STAT_AREA].argmax())
        fraction = stats[main, cv2.CC_STAT_AREA] / mask.size
        if 0.003 < fraction < 0.97:
            return np.where(labels == main, 255, 0).astype(np.uint8)
    raise SubjectError("Chưa phân biệt được chủ thể với nền. Hãy thử tách nét vẽ.")


def _refine(image, probability, base):
    """Dùng màu gốc để chỉnh tay, giày và khe nền. Giữ bản đầu nếu GrabCut tràn."""
    inside = cv2.erode(base, np.ones((3, 3), np.uint8)) > 0
    near = cv2.dilate(base, np.ones((5, 5), np.uint8)) > 0
    seeds = np.where(base > 0, cv2.GC_PR_FGD, cv2.GC_PR_BGD).astype(np.uint8)
    seeds[(inside & (probability > 0.65)) | ((base > 0) & (probability > 0.88))] = (
        cv2.GC_FGD
    )
    # Chặn vùng khán đài và cỏ ở khe nách, khe chân. Vẫn cho phép
    # GrabCut đi xa hơn ở đầu ngón nếu mô hình thấy một phần bàn tay.
    seeds[~near & (probability < 0.01)] = cv2.GC_BGD
    if image.shape[2] == 4:
        seeds[image[..., 3] == 0] = cv2.GC_BGD
    if not np.any(seeds == cv2.GC_FGD) or not np.any(seeds == cv2.GC_BGD):
        return base
    try:
        cv2.grabCut(image[..., :3], seeds, None, None, None, 2, cv2.GC_INIT_WITH_MASK)
        refined = _main_region((seeds & 1).astype(np.float32), image)
    except (cv2.error, SubjectError):
        return base
    overlap = cv2.countNonZero(base & refined) / cv2.countNonZero(base | refined)
    return refined if overlap >= 0.55 else base


def _light_mask(image, model):
    """Ảnh BGR/BGRA chưa lọc, không gồm lề → mặt nạ uint8 có giá trị 0 hoặc 255."""
    try:
        session = _session(model)
        probability = _predict(session, image)
    except (OSError, ValueError) as exc:
        raise SubjectError(
            "Kiểm tra U²-NetP. Chạy python -m tools.download_models"
        ) from exc
    except (
        Exception
    ) as exc:  # ONNX Runtime dùng lớp lỗi riêng khi thiếu DLL hoặc không chạy được.
        raise SubjectError("Không chạy được U²-NetP. Kiểm tra ONNX Runtime.") from exc
    base = _main_region(probability, image)
    return _refine(image, probability, base)


@lru_cache(maxsize=1)
def _locator():
    from mediapipe.tasks.python import BaseOptions, vision

    weights = read_model(WEBCAM_MODEL, WEBCAM_MODEL.name)
    options = vision.PoseLandmarkerOptions(
        base_options=BaseOptions(model_asset_buffer=weights),
        running_mode=vision.RunningMode.IMAGE,
        num_poses=3,
        min_pose_detection_confidence=0.4,
        output_segmentation_masks=True,
    )
    return vision.PoseLandmarker.create_from_options(options)


def _person_map(image):
    """Chọn người chiếm diện tích lớn nhất. Chế độ ảnh tĩnh không mở camera."""
    if not WEBCAM_MODEL.is_file():
        return None
    try:
        import mediapipe as mp

        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        result = _locator().detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
        if result.segmentation_masks:
            best = max((m.numpy_view() for m in result.segmentation_masks), key=np.sum)
            # Tùy bản MediaPipe, một mặt nạ có dạng H×W hoặc H×W×1.
            return np.uint8(best.reshape(image.shape[:2]).clip(0, 1) * 255 + 0.5)
    except (OSError, ValueError, RuntimeError, ImportError, AttributeError) as exc:
        logger.warning("Không định vị được người trong ảnh: %s", exc)
    return None


def _details(image):
    """BiRefNet Lite trả logits. Chỉ nội suy sau khi đã đổi sang xác suất."""
    session = _session(DETAIL_MODEL)
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    pixels = cv2.resize(rgb, (1024, 1024), interpolation=cv2.INTER_LANCZOS4)
    pixels = pixels.astype(np.float32) / 255
    pixels -= (0.485, 0.456, 0.406)
    pixels /= (0.229, 0.224, 0.225)
    tensor = np.ascontiguousarray(pixels.transpose(2, 0, 1)[None])
    raw = session.run(None, {session.get_inputs()[0].name: tensor})[0][0, 0]
    if not np.isfinite(raw).all():
        raise SubjectError("Không xác định được đường viền.")
    probability = 1 / (1 + np.exp(-np.clip(raw, -30, 30)))
    return np.uint8(255 * cv2.resize(probability, image.shape[1::-1]) + 0.5)


def _combine(detail, person):
    """Giữ viền chi tiết khi hai mô hình đồng ý, loại người và vật ở xa."""
    if person is None or person.max() < 128:
        return detail
    human, foreground = person >= 128, detail >= 128
    overlap = np.count_nonzero(human & foreground) / np.count_nonzero(human | foreground)
    if overlap >= 0.65:
        return detail
    _, _, w, h = cv2.boundingRect(human.astype(np.uint8))
    # Làm mềm đường bao của bộ định vị, dùng độ tương phản từ BiRefNet ở mép.
    radius = max(1, max(w, h) * 0.018)
    guide = cv2.GaussianBlur(person, (0, 0), radius)
    return cv2.addWeighted(detail, 1.0, guide, 3.0, -382.5)


def _main_alpha(alpha, image):
    """Chỉ dùng vùng lõi để chọn chủ thể. Giữ mức alpha lẻ ở tóc và đầu ngón."""
    alpha = alpha.copy()
    if image.shape[2] == 4:
        alpha[image[..., 3] == 0] = 0
    count, labels, stats, _ = cv2.connectedComponentsWithStats(np.uint8(alpha >= 96))
    if count <= 1:
        raise SubjectError("Chưa tìm được chủ thể.")
    largest = 1 + stats[1:, cv2.CC_STAT_AREA].argmax()
    if not 0.003 < stats[largest, cv2.CC_STAT_AREA] / alpha.size < 0.97:
        raise SubjectError("Chưa tách được chủ thể khỏi nền.")
    inside = np.uint8(labels == largest)
    edge = cv2.dilate(inside, None, iterations=2)
    alpha[(edge == 0) | (alpha < 16)] = 0
    alpha[alpha >= 242] = 255
    # Tròng mắt và nét mặt tối có thể bị dự đoán thành lỗ nền.
    # Chỉ khép lỗ nhỏ nằm kín trong nửa trên, không lấp khe nách thông ra ngoài.
    x, y, w, h, area = stats[largest]
    face = alpha[y : y + h // 2, x : x + w]
    if face.size:
        cartoon = white_canvas(image)
        # Trên giấy trắng, viền mắt và răng cũng có thể chỉ bị bán trong
        # suốt. Tìm cả phần viền đó, rồi chỉ đắp kín ở giữa khuôn mặt.
        _, holes, boxes, _ = cv2.connectedComponentsWithStats(
            np.uint8(face < (242 if cartoon else 128))
        )
        color = image[y : y + h // 2, x : x + w, :3]
        # Mảng trắng khép kín ở mắt và răng của hình màu cũng là tiền cảnh.
        # Giới hạn quanh trục mặt để không lấp khoảng trống ở khuỷu.
        for i, (a, b, dx, dy, size) in enumerate(boxes[1:], 1):
            if a == 0 or b == 0 or a + dx >= w or b + dy >= len(face):
                continue
            if size > area * 0.022 or max(dx, dy) > 0.14 * h:
                continue
            box = np.s_[b : b + dy, a : a + dx]
            hole = holes[box] == i
            interior = (
                cartoon and abs(a + dx / 2 - w / 2) < w * 0.15 and b + dy < h * 0.32
            )
            if not interior:
                hole &= face[box] < 128
                if size < 3 or np.count_nonzero(hole) < 3:
                    continue
            if interior or np.mean(color[box][hole].max(axis=1) < 100) > 0.55:
                face[box][hole] = 255
    if image.shape[2] == 4:
        alpha[image[..., 3] == 0] = 0
    return alpha


def subject_mask(image, model=None):
    """BGR/BGRA không có lề → mặt nạ alpha uint8, cùng kích thước ảnh nguồn."""
    if image.shape[2] == 4:
        # PNG cắt sẵn có biên trong suốt. make_bgra sẽ nhân alpha gốc đúng một lần.
        source = image[..., 3]
        rim = np.concatenate((source[0], source[-1], source[:, 0], source[:, -1]))
        if np.mean(rim == 0) > 0.5 and 0 < np.mean(source > 0) < 0.93:
            return cv2.compare(source, 0, cv2.CMP_GT)
    if model is not None:
        return _light_mask(image, model)
    h, w = image.shape[:2]
    if max(h, w) > 2048:
        scale = 2048 / max(h, w)
        small = cv2.resize(image, (max(1, round(w * scale)), max(1, round(h * scale))),
                           interpolation=cv2.INTER_AREA)
        alpha = cv2.resize(subject_mask(small), (w, h))
        if image.shape[2] == 4:
            alpha[image[..., 3] == 0] = 0
        return alpha
    person = _person_map(image)
    if DETAIL_MODEL.is_file():
        try:
            return _main_alpha(_combine(_details(image), person), image)
        except Exception as exc:  # noqa: BLE001 - lỗi riêng của ONNX Runtime theo phiên bản.
            logger.warning("Không dùng được BiRefNet, thử phương án nhẹ: %s", exc)
    if person is not None:
        try:
            return _main_alpha(person, image)
        except SubjectError:
            pass
    return _light_mask(image, SUBJECT_MODEL)
