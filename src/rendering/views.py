"""Ghép các hình nhìn nghiêng vào khung xương 2D của ảnh chính diện."""

import cv2
import numpy as np

from src.rendering.shoulder import SpreadShoulder
from src.rigging.body_parts import Part
from src.rigging.skeleton import Skeleton

ANGLES = (-60, -35, 0, 35, 60)


def _fit(image, width, height):
    # Nội suy trên màu đã nhân alpha, tránh viền trắng hoặc đen ở tóc.
    texture = cv2.cvtColor(image, cv2.COLOR_RGBA2mRGBA)
    resized = cv2.resize(texture, (width, height), interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(resized, cv2.COLOR_mRGBA2RGBA)


def _collar_only(torso, head, height):
    """Bỏ phần mặt cũ trên lớp thân, giữ đường cổ áo dưới ảnh AI."""
    x0, y0 = np.rint(np.subtract(torso.origin, head.origin)).astype(int)
    h, w = head.image.shape[:2]
    depth = min(height - y0, len(torso.image) - 1)
    if depth <= 0 or y0 < 0:
        return torso
    pixels = torso.image.copy()
    x = np.arange(pixels.shape[1]) + x0
    center = head.anchor[0]
    # Nếu đã cắt bỏ dải cổ khi tạo ảnh AI, phần dưới dải đó vẫn là
    # cổ gốc. Với hình vẽ, miệng có thể nằm ngay trên hàng cuối của đầu.
    if height < h:
        # Thu dần hai góc trên của cổ. Chỉ xóa vùng chồng lên đầu cũ.
        band = (x >= 0) & (x < w)
        overlap = head.image[y0:y0 + depth, x[band], 3] > 0
        radius = np.linspace(0.18 * w, 0.34 * w, depth)[:, None]
        trim = overlap & (np.abs(x[band] - center) > radius)
        pixels[:depth, band] = np.where(trim[..., None], 0, pixels[:depth, band])
    else:
        # Mở rộng màu cổ lên dưới cằm. Xóa cả viền khử răng cưa
        # ngoài mặt nạ đầu để không sót nét má ở phía đối diện.
        margin = max(1, round(w * 0.04))
        end = min(depth + margin, len(pixels) - 1)
        # Dò bề rộng cổ sát cổ áo. Chỉ dùng màu ở giữa để tránh vệt
        # trắng chạy dọc mép JPEG. Thu dần về gáy ở phía trên.
        source = torso.image[min(end + 1, len(pixels) - 1)]
        valid = (np.abs(x - center) <= w * 0.10) & (source[:, 3] > 127)
        if not valid.any():
            return torso
        color = np.median(source[valid], axis=0)
        same = np.max(np.abs(source - color), axis=1) < 32
        same &= np.abs(x - center) < w * 0.24
        if same.any():
            center = np.median(x[same])
        half = np.clip(same.sum() / 2, w * 0.09, w * 0.17)
        for row in range(end):
            face = np.flatnonzero(head.image[min(h - 1, y0 + row), :, 3])
            if not face.size:
                continue
            band = (x >= face[0] - margin) & (x <= face[-1] + margin)
            pixels[row, band] = 0
            radius = half * (0.58 + 0.42 * min(1, row / depth))
            neck = band & (np.abs(x - center) < radius)
            pixels[row, neck] = color
    return Part(pixels, torso.origin, torso.anchor)


def _shape_chin(image, pivot, angle, neck_width):
    """Bo đường cắt ngang ở đáy ảnh AI bằng alpha, không ghép mặt gốc lên."""
    h, w = image.shape[:2]
    y, x = np.indices((h, w), dtype=np.float32)
    # Phía trước giữ cằm, phía sau thu sớm hơn về gáy.
    u = (x - pivot) * np.sign(angle)
    limit = np.maximum(0, np.abs(u) - neck_width / 2)
    slope = np.where(u > 0, 0.27, 0.74)
    edge = h - 0.45 - limit * slope
    weight = np.clip(edge - y + 0.5, 0, 1)
    back = 0.21 * w + (h - 1 - y) * 0.69
    weight *= np.clip(back + u + 0.5, 0, 1)
    image[..., 3] = np.rint(image[..., 3] * weight)
    return image


def _lost_ink(source, generated):
    """Phát hiện hình vẽ phẳng bị tô đen mảng sáng, ví dụ lòng trắng mắt."""
    rgb = source[..., :3]
    inside = source[..., 3] > 127
    flat = np.max(cv2.absdiff(rgb, cv2.blur(rgb, (3, 3))), axis=2) < 2
    if not inside.any() or flat[inside].mean() < 0.45:
        return False
    before = rgb[inside]
    after = generated[generated[..., 3] > 127, :3]
    if not after.size:
        return True
    dark = (after.max(1) < 55).mean() - (before.max(1) < 55).mean()
    white = (before.min(1) > 216).mean()
    return dark > 0.13 or (white > 0.06 and (after.min(1) > 216).mean() < 0.4 * white)


def protect_drawing(source, generated, angle):
    if not _lost_ink(source, generated):
        return generated
    # Một số đầu vẽ phẳng bị mô hình coi như tấm bìa. Dùng lại nét gốc
    # với phép đổi tọa độ 2D, không sửa hay ghi đè ảnh AI trên đĩa.
    h, w = source.shape[:2]
    width = max(1, round(w * (1 - 0.13 * abs(angle) / 60)))
    columns = _shirt_columns(w, width, angle)
    mx, my = np.meshgrid(columns, np.arange(h, dtype=np.float32))
    texture = cv2.cvtColor(source, cv2.COLOR_RGBA2mRGBA)
    turned = cv2.remap(texture, mx, my, cv2.INTER_LINEAR)
    return cv2.cvtColor(turned, cv2.COLOR_mRGBA2RGBA)


def _shirt_columns(w, width, angle):
    """Hoành độ nguồn của từng cột đích, dùng chung cho áo và khớp."""
    u = np.linspace(0, 1, width, dtype=np.float32)
    return (u - (angle / 60) * 0.52 * u * (1 - u)) * (w - 1)


def _turn_shirt(torso, columns, texture, anchor, shoulders):
    # Hai ống quần giữ kích thước gốc. Thu dần độ biến dạng áo về 0
    # trước cạp quần, tránh lộ dải cạp ở phía đối diện khi quay.
    h, w = texture.shape[:2]
    y, x = np.indices((h, w), dtype=np.float32)
    shift = torso.anchor[0] - anchor[0]
    u = x - float(shift)
    source = np.interp(u, np.arange(len(columns)), columns)
    source += (u - np.clip(u, 0, len(columns) - 1)) * w / len(columns)
    span = max(1, torso.anchor[1] - shoulders)
    t = np.clip((y - float(shoulders)) / float(span), 0, 1)
    fade = np.clip((t - 0.13) / 0.72, 0, 1)
    fade = fade * fade * (3 - 2 * fade)
    mx = source + (x - source) * fade
    turned = cv2.remap(texture, mx.astype(np.float32), y, cv2.INTER_LINEAR)
    return cv2.cvtColor(turned, cv2.COLOR_mRGBA2RGBA)


def _round_joint(arm, side):
    """Bù phần khớp tròn bị bảng thân che trên hình vẽ có đường cắt thẳng."""
    if arm.shoulder is not None or arm.contact is None:
        return None
    cx, cy = np.rint(arm.anchor).astype(int)
    h, w = arm.image.shape[:2]
    radius = cy
    if radius < 8 or 2 * radius >= h or not 0 <= cx < w:
        return None
    sign = -1 if side == "l" else 1
    mask = arm.image[..., 3] >= 128
    # Chỉ bù nếu cung ngoài khớp với đường tròn và đường cắt đi qua tâm.
    y, x = np.nonzero(mask[:cy + 1])
    u = (x - cx) * sign
    if not x.size or mask[cy, cx] or np.max(u) > radius * 1.1:
        return None
    arc = np.full(cy + 1, -1)
    np.maximum.at(arc, y, u)
    if np.mean(np.abs(np.hypot(arc, np.arange(cy + 1) - cy) - radius)) > 0.08 * radius:
        return None
    if not ((u < -radius / 3) & (y < cy / 2)).any():
        return None
    # Lấy màu đối xứng từ phần cung còn nhìn thấy. Không thay pixel gốc.
    pad = max(0, radius - (cx if sign == 1 else w - cx - 1))
    left = pad if sign == 1 else 0
    image = cv2.copyMakeBorder(arm.image, 0, 0, left, pad - left, cv2.BORDER_CONSTANT)
    yy, xx = np.indices(image.shape[:2])
    dx, dy = xx - cx - left, yy - cy
    missing = (image[..., 3] == 0) & (dx * sign <= radius * 0.2)
    missing &= dx**2 + dy**2 <= radius**2
    # Tránh lấy lại khoảng trống dọc chính đường cắt khi phản chiếu.
    r = np.hypot(dx[missing], dy[missing])
    along = np.maximum(radius * 0.22, np.abs(dx[missing]))
    sx = np.clip(cx + sign * np.rint(along).astype(int), 0, w - 1)
    sy = cy - np.rint(np.sqrt(np.maximum(0, r * r - along * along))).astype(int)
    image[missing] = arm.image[sy, sx]
    anchor = (arm.anchor[0] + left, arm.anchor[1])
    return Part(image, (arm.origin[0] - left, arm.origin[1]), anchor)


def side_view(front, image, angle, whole_body, head_height=None, *, portrait=None, drawn=False):
    skeleton, original = front
    rest = skeleton.rest
    parts = original.copy()
    head = original["head"]
    original_height, w = head.image.shape[:2]
    h = head_height or original_height
    if portrait is None:
        portrait = h != original_height
    scale = (0.72 if abs(angle) == 60 else 0.88) if whole_body else 1.0
    width = round(np.clip(h * image.shape[1] / image.shape[0], w * 0.85, w * 1.18))
    texture = image if drawn else _fit(image, width, h)
    if drawn:
        # Cằm nghiêng cong lên hai bên. Chồng lên cổ áo một đoạn ngắn
        # để hai nét viền gặp nhau cả khi thân nghiêng theo động tác.
        anchor = (head.anchor[0], head.anchor[1] - (5 if abs(angle) == 60 else 3))
    elif portrait:
        drop = round(min(2, (original_height - h) * 0.25))
        anchor = (width * (0.5 - 0.08 * angle / 60), head.anchor[1] - drop)
        # Tránh nội suy hai lần làm nhòe các khuôn mặt nhỏ.
        anchor = tuple(rest["neck"] - np.rint(rest["neck"] - anchor))
        _shape_chin(texture, anchor[0], angle, 0.32 * width)
        if "torso" in original:
            parts["torso"] = _collar_only(original["torso"], head, h)
            if h < original_height:
                # Chỉ làm mềm mép dưới ở gáy. Không trộn lại nửa dưới mặt gốc.
                overlap = round(head.origin[1] + h + drop - original["torso"].origin[1])
                fade = max(1, min(overlap, round(0.09 * h)))
                offset = (np.arange(width) - anchor[0]) * np.sign(angle) / width
                fade_in = np.clip((0.38 - offset) / 0.20, 0, 1)
                texture[-fade:, :, 3] = np.rint(texture[-fade:, :, 3] * (
                    1 - np.linspace(0, 1, fade)[:, None] * fade_in
                ))
    else:
        # Tóc hoặc râu của mẫu nhiều lớp có thể làm lệch tâm hộp bao.
        chin = np.nonzero(image[round(image.shape[0] * 0.86) :, :, 3] > 127)[1]
        center = (np.median(chin) + 0.5) / image.shape[1] if chin.size else 0.5
        anchor = (width * (center - 0.04 * angle / 60), head.anchor[1] - min(3, h * 0.02))
    parts["head"] = Part(texture, tuple(rest["neck"] - anchor), anchor)
    if not whole_body or "torso" not in original:
        return skeleton, parts

    torso = parts["torso"]
    w = torso.image.shape[1]
    width = max(1, round(w * scale))
    anchor = (torso.anchor[0] * width / w, torso.anchor[1])
    columns = _shirt_columns(w, width, angle)
    left = rest["hip"][0] - anchor[0]
    if portrait:
        neck = rest["neck"][0]
        shifted = left + np.interp(neck - torso.origin[0], columns, np.arange(width))
        point = (parts["head"].anchor[0] + round(neck - shifted), parts["head"].anchor[1])
        parts["head"].anchor = point
        parts["head"].origin = tuple(rest["neck"] - point)
    shirt = torso.premultiplied
    for side in "lr":
        name = f"upper_arm_{side}"
        if name not in original:
            continue
        arm = original[name]
        joint = _round_joint(arm, side)
        if joint is None:
            continue
        parts[name] = joint
        # Bỏ miếng đệm nhân tạo phía sau khớp, chỉ trên bản sao nghiêng.
        if shirt is torso.premultiplied:
            shirt = shirt.copy()
        y, x = np.nonzero(arm.image[..., 3] == 255)
        x += arm.origin[0] - torso.origin[0]
        y += arm.origin[1] - torso.origin[1]
        inside = (x >= 0) & (x < w) & (y >= 0) & (y < len(shirt))
        shirt[y[inside], x[inside]] = 0
    rigid = shirt is not torso.premultiplied
    if rigid:
        # Thân máy có cạnh thẳng và không có gấu áo.
        mx, my = np.meshgrid(columns, np.arange(len(shirt), dtype=np.float32))
        color = cv2.remap(shirt, mx, my, cv2.INTER_LINEAR)
        turned = cv2.cvtColor(color, cv2.COLOR_mRGBA2RGBA)
    else:
        shoulders = max(rest["shoulder_l"][1], rest["shoulder_r"][1]) - torso.origin[1]
        turned = _turn_shirt(torso, columns, shirt, anchor, shoulders)
        anchor = torso.anchor
    parts["torso"] = Part(turned, tuple(rest["hip"] - anchor), anchor)
    # Dời nguyên chuỗi chi. Các góc nghỉ, chiều dài xương tay chân và
    # lớp ảnh người dùng đã chỉnh không đổi khi chuyển qua lại các hướng.
    positions = {name: point.copy() for name, point in rest.items()}
    for side in "lr":
        for chain in (("shoulder", "elbow", "wrist"), ("hip", "knee", "ankle")):
            start = rest[f"{chain[0]}_{side}"]
            # Đảo đúng ánh xạ dùng trong remap. Chỉ co theo bề rộng
            # sẽ làm tay tách khỏi mép áo khi đường cắt nằm sâu bên trong.
            x = start[0] - torso.origin[0]
            offset = x - np.clip(x, 0, w - 1)
            if chain[0] == "hip":
                axis = rest["hip"][0]
                dest = axis + (start[0] - axis) * (
                    scale if rigid else 0.5 + 0.5 * scale
                )
            else:
                dest = left + np.interp(x, columns, np.arange(width)) + offset
                # Thân thu lại nhưng tay vẫn giữ nguyên bề rộng. Chừa
                # dải chồng ở nách để hai mép xiên không tách nhau.
                arm = parts.get(f"upper_arm_{side}")
                near = (side == "l") == (angle < 0)
                if (
                    arm
                    and arm.shoulder
                    and (near or isinstance(arm.shoulder, SpreadShoulder))
                ):
                    factor = 0.16 if isinstance(arm.shoulder, SpreadShoulder) else 0.14
                    inset = min(3, (1 - scale) * factor * w)
                    dest += inset if side == "l" else -inset
            shift = dest - start[0]
            for joint in chain:
                positions[f"{joint}_{side}"][0] += shift
    # Thu bề ngang giày và ống quần theo góc. Dời cả ba khớp cùng nhau
    # để không đổi chiều dài xương, giữ nguyên các lớp chính diện.
    far = "r" if angle > 0 else "l"
    for side in "lr":
        for prefix in ("thigh", "shin"):
            key = f"{prefix}_{side}"
            if key not in parts:
                continue
            layer = parts[key]
            h, w = layer.image.shape[:2]
            factor = 1 - (1 - scale) * (0.68 if side == far else 0.22)
            width = max(1, round(w * factor))
            texture = _fit(layer.image, width, h)
            if side == far:
                texture[..., :3] = np.rint(
                    texture[..., :3] * (1 - 0.11 * abs(angle) / 60)
                )
            center = (layer.anchor[0] * width / w, layer.anchor[1])
            start = "hip" if prefix == "thigh" else "knee"
            origin = positions[f"{start}_{side}"] - center
            parts[key] = Part(texture, tuple(origin), center)
            parts[key].contact = layer.contact
    return Skeleton(positions), parts
