"""Hiển thị webcam hoặc video và các khớp cùng khung hình trong bảng điều khiển."""

from itertools import pairwise

import cv2
import pygame as pg

from src.ui.display import bgr_to_surface
from src.ui.studio import ACCENT, INK, MUTED, WHITE, box, disk, font, icon, label

VIDEO = pg.Rect(892, 120, 264, 166)
BONES = [
    ("shoulder_l", "shoulder_r"),
    ("hip_l", "hip_r"),
    ("nose", "neck"),
]
for side in ("l", "r"):
    for chain in (("shoulder", "elbow", "wrist", "index"), ("shoulder", "hip", "knee", "ankle", "toe")):
        BONES.extend((f"{a}_{side}", f"{b}_{side}") for a, b in pairwise(chain))


def _overlay(image, landmarks):
    """Vẽ vào bản thu nhỏ BGR, giữ nguyên ảnh đầu vào của bộ theo dõi."""
    h, w = image.shape[:2]
    points = {name: (round(u * (w - 1)), round(v * (h - 1))) for name, (u, v) in landmarks.items()}
    if "shoulder_l" in points and "shoulder_r" in points:
        left, right = points["shoulder_l"], points["shoulder_r"]
        points["neck"] = ((left[0] + right[0]) // 2, (left[1] + right[1]) // 2)
    segments = [(points[a], points[b]) for a, b in BONES if a in points and b in points]
    # Viền tối giữ nét xanh ngọc và chấm cam rõ trên cả áo sáng lẫn nền tối.
    dark = (29, 36, 31)
    for thickness, color in ((4, dark), (2, (185, 250, 83))):
        for start, end in segments:
            cv2.line(image, start, end, color, thickness, cv2.LINE_AA)
    for xy in points.values():
        cv2.circle(image, xy, 4, dark, -1, cv2.LINE_AA)
        cv2.circle(image, xy, 3, (246, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(image, xy, 2, (32, 107, 244), -1, cv2.LINE_AA)
    return bool(segments)


def _timer(seconds):
    minutes, seconds = divmod(int(seconds), 60)
    return f"{minutes}:{seconds:02d}"


def draw_preview(surface, frame, landmarks, paused=False, *, clip=None):
    icon(surface, "movie" if clip else "camera", VIDEO.left + 10, 100, INK, 19)
    title = clip.path.stem if clip else "Webcam"
    if clip and font(14, 750).size(title)[0] > 125:
        title = title[:20]
        while font(14, 750).size(title + "…")[0] > 125:
            title = title[:-1]
        title += "…"
    label(surface, title, VIDEO.left + 27, 100, 14 if clip else 16, INK, 750)
    box(surface, VIDEO.inflate(4, 4), INK, 4)
    if frame is None:
        label(surface, "Chưa có hình ảnh", *VIDEO.center, 14, WHITE, 550, "center")
        state, color = "Mất tín hiệu", "#CA4726"
    else:
        h, w = frame.shape[:2]
        rect = pg.Rect(0, 0, w, h).fit(VIDEO)
        preview = cv2.resize(frame, rect.size, interpolation=cv2.INTER_AREA)
        tracked = _overlay(preview, landmarks)
        surface.blit(bgr_to_surface(preview), rect)
        if paused:
            state, color = "Tạm dừng", MUTED
        elif tracked:
            state, color = "Đang theo dõi", "#24815E"
        else:
            state, color = "Chưa rõ tư thế", "#C56A0C"
    if clip and frame is not None:
        if tracked or paused:
            if clip.duration < 60:
                state = f"{clip.position:.1f} / {clip.duration:.1f} s".replace(".", ",")
            else:
                state = f"{_timer(clip.position)} / {_timer(clip.duration)}"
        width = round(VIDEO.w * clip.position / clip.duration)
        pg.draw.rect(surface, ACCENT, (VIDEO.x, VIDEO.bottom - 3, width, 3))
    text = label(surface, state, VIDEO.right, 100, 13, MUTED, 550, "midright")
    disk(surface, text.left - 10, 100, 4, color)
