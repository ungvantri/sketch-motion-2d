"""Các màn hình tương tác bằng PyGame: vẽ nhân vật -> sửa mặt nạ -> chỉnh khớp.

Mỗi hàm chạy vòng lặp sự kiện cho tới khi người dùng nhấn Enter, rồi trả kết quả.
"""

import cv2
import numpy as np
import pygame

from src.compositing.layers import alpha_over
from src.preprocessing.foreground import make_rgba
from src.preprocessing.normalize import resize_keep_ratio
from src.ui.display import show
from src.ui.editor import DrawingCanvas, JointEditor, MaskEditor, View

WORK_SIZE = (400, 500)         # kích thước ảnh làm việc của nhân vật
PREVIEW_SIZE = (600, 750)      # cửa sổ xem trước khi sửa mặt nạ / khớp (phóng 1.5 lần)

BONES_TO_DRAW = [("hip", "neck"), ("neck", "head_top"), ("shoulder_l", "elbow_l"),
                 ("elbow_l", "wrist_l"), ("shoulder_r", "elbow_r"), ("elbow_r", "wrist_r"),
                 ("hip_l", "knee_l"), ("knee_l", "ankle_l"), ("hip_r", "knee_r"), ("knee_r", "ankle_r")]


def _quit_or_enter(event):
    if event.type == pygame.QUIT:
        raise SystemExit
    return event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER)


def run_drawing_screen(screen):
    """Vẽ nhân vật bằng chuột. Enter: xong, C: xóa hết."""
    canvas, prev = DrawingCanvas(*WORK_SIZE), None
    while True:
        for e in pygame.event.get():
            if _quit_or_enter(e):
                return canvas.img
            if e.type == pygame.KEYDOWN and e.key == pygame.K_c:
                canvas.clear()
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                prev = e.pos
            elif e.type == pygame.MOUSEMOTION and e.buttons[0] and prev:
                canvas.stroke(prev, e.pos)
                prev = e.pos
            elif e.type == pygame.MOUSEBUTTONUP:
                prev = None
        show(screen, canvas.img, "Ve nhan vat bang chuot | Enter: xong | C: xoa")


def run_mask_screen(screen, drawing, mask):
    """Sửa mặt nạ: chuột trái tô thêm, chuột phải xóa bớt. Vùng đã xóa hiện nền tối."""
    _, s, dx, dy = resize_keep_ratio(drawing, *PREVIEW_SIZE)
    editor, held = MaskEditor(mask, s, dx, dy), None
    dark = np.full(drawing.shape, (60, 40, 40), np.uint8)
    while True:
        for e in pygame.event.get():
            if _quit_or_enter(e):
                return mask
            if e.type == pygame.MOUSEBUTTONDOWN and e.button in (1, 3):
                held = e.button
                editor.paint(*e.pos, radius=6, add=(held == 1))
            elif e.type == pygame.MOUSEMOTION and held:
                editor.paint(*e.pos, radius=6, add=(held == 1))
            elif e.type == pygame.MOUSEBUTTONUP:
                held = None
        preview, _, _, _ = resize_keep_ratio(alpha_over(dark, make_rgba(drawing, mask)), *PREVIEW_SIZE)
        show(screen, preview, "Chuot trai: to them | Chuot phai: xoa | Enter: xong")


def run_joint_screen(screen, drawing, mask, joints):
    """Kéo thả các khớp cho đúng vị trí trên nét vẽ. Enter: xong."""
    preview, s, dx, dy = resize_keep_ratio(drawing, *PREVIEW_SIZE)
    editor = JointEditor(joints, View(s, dx, dy))
    while True:
        for e in pygame.event.get():
            if _quit_or_enter(e):
                return editor.result()
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                editor.press(*e.pos)
            elif e.type == pygame.MOUSEMOTION and e.buttons[0]:
                editor.drag(*e.pos)
            elif e.type == pygame.MOUSEBUTTONUP:
                editor.release()
        canvas = preview.copy()
        pts = {k: tuple(int(v) for v in editor.view.to_screen(*xy)) for k, xy in editor.joints.items()}
        for a, b in BONES_TO_DRAW:
            cv2.line(canvas, pts[a], pts[b], (0, 0, 255), 2)
        for name, p in pts.items():
            cv2.circle(canvas, p, 7, (0, 255, 255) if name == editor.selected else (255, 0, 0), -1)
        show(screen, canvas, "Keo tha cac khop (cham do) cho dung net ve | Enter: xong")
