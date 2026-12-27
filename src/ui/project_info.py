"""Thông tin từ bìa đồ án, dùng chung cho mọi màn hình SketchMotion."""

import pygame as pg

from src.ui.studio import (
    ACCENT, BG, INK, LINE, MUTED, SIZE, WORK_HEIGHT, WORK_WIDTH, disk, icon, label, rule,
)

TITLE_LINES = (
    "Ứng dụng xử lý ảnh số",
    "trong hoạt họa hình vẽ 2D",
    "theo chuyển động",
    "người dùng thời gian thực",
)
MEMBERS = (
    ("Nguyễn Quang Vinh", "24110385"),
    ("Nguyễn Minh Huân", "24110220"),
    ("Ung Văn Trí", "24110361"),
)
PANEL = pg.Rect(WORK_WIDTH, 0, SIZE[0] - WORK_WIDTH, WORK_HEIGHT)


def draw_project_info(surface):
    """Cột cố định bên phải, tách khỏi sân khấu và các nút thao tác."""
    x, right = PANEL.left + 24, PANEL.right - 24
    pg.draw.rect(surface, "#F0EFE8", PANEL)
    pg.draw.line(surface, LINE, PANEL.topleft, PANEL.bottomleft)
    icon(surface, "rig", x + 12, 38, ACCENT, 25)
    label(surface, "XỬ LÝ ẢNH SỐ", x + 38, 38, 18, INK, 950)
    rule(surface, 76, PANEL.left, PANEL.right)
    label(surface, "ĐỀ TÀI", x, 127, 15, ACCENT, 950)
    for i, line in enumerate(TITLE_LINES):
        label(surface, line, x, 169 + i * 30, 19, INK, 750)
    rule(surface, 307, x, right)
    label(surface, "THÀNH VIÊN NHÓM 6", x, 351, 15, ACCENT, 950)
    for i, (name, student_id) in enumerate(MEMBERS):
        y = 419 + i * 105
        disk(surface, x + 20, y, 20, BG)
        label(surface, f"{i + 1:02}", x + 20, y, 15, ACCENT, 950, "center")
        label(surface, name, x + 54, y - 13, 18, INK, 750)
        label(surface, f"MSSV  {student_id}", x + 54, y + 14, 15, MUTED, 550)
