"""Tách chủ thể chính trên ảnh nhiều chi tiết bằng U²-NetP, chỉ suy luận cục bộ."""

from functools import lru_cache

import cv2
import numpy as np

from src.model_files import read_model
from src.paths import SUBJECT_MODEL


class SubjectError(ValueError):
    """Không có kết quả đủ tin cậy để thay mặt nạ hiện tại."""


def needs_subject(image, mask):
    """Xét vùng nội dung trước lọc. Bỏ qua PNG đã có alpha và nền giấy sáng."""
    if min(mask.shape) < 48 or (image.shape[2] == 4 and np.any(image[..., 3] < 255)):
        return False
    color = image[..., :3]
    edges = np.concatenate((color[0], color[-1], color[:, 0], color[:, -1]))
    median = np.median(edges, axis=0)
    spread = np.percentile(np.abs(edges - median).max(axis=1), 85)
    if spread <= 24:
        return False
    # Nền cảnh vật thường có nhiều màu ở mép. Otsu cũng dễ giữ nguyên cả
    # khung khi hậu cảnh tối hoặc có nhiều vùng cách nhau.
    coverage = cv2.countNonZero(mask) / mask.size
    chroma = np.percentile(np.ptp(edges, axis=1), 85)
    return coverage > 0.78 or coverage < 0.01 or median.max() < 150 or chroma > 36


@lru_cache(maxsize=1)
def _session(path):
    import onnxruntime as ort

    options = ort.SessionOptions()
    options.intra_op_num_threads = 3
    data = read_model(path, SUBJECT_MODEL.name)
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
    near = cv2.dilate(base, np.ones((13, 13), np.uint8)) > 0
    seeds = np.where(base > 0, cv2.GC_PR_FGD, cv2.GC_PR_BGD).astype(np.uint8)
    seeds[(inside & (probability > 0.85)) | ((base > 0) & (probability > 0.92))] = (
        cv2.GC_FGD
    )
    seeds[~near & (probability < 0.002)] = cv2.GC_BGD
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


def subject_mask(image, model=SUBJECT_MODEL):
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
