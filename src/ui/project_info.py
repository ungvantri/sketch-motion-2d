"""Thông tin từ bìa đồ án, dùng chung cho mọi màn hình SketchMotion."""

import pygame as pg

from src.ui.studio import ACCENT, INK, LINE, MUTED, SIZE, WORK_HEIGHT, label, rule

TITLE_LINES = (
    "Ứng dụng xử lý ảnh số trong hoạt họa hình vẽ 2D",
    "theo chuyển động người dùng thời gian thực",
)
MEMBERS = (
    ("Nguyễn Quang Vinh", "24110385"),
    ("Nguyễn Minh Huân", "24110220"),
    ("Ung Văn Trí", "24110361"),
)
PANEL = pg.Rect(0, WORK_HEIGHT, SIZE[0], SIZE[1] - WORK_HEIGHT)


def draw_project_info(surface):
    """Hai dòng tên đề tài và ba cột họ tên, MSSV dưới thanh trạng thái."""
    y = PANEL.top
    pg.draw.rect(surface, "#F0EFE8", PANEL)
    rule(surface, y, 0, PANEL.right)
    pg.draw.line(surface, LINE, (546, y + 16), (546, y + 80))
    label(surface, "ĐỀ TÀI MÔN XỬ LÝ ẢNH SỐ", 32, y + 21, 14, ACCENT, 950)
    for i, line in enumerate(TITLE_LINES):
        label(surface, line, 32, y + 48 + i * 24, 18, INK, 750)

    label(surface, "THÀNH VIÊN NHÓM 6", 583, y + 21, 14, ACCENT, 950)
    for x, (name, student_id) in zip((583, 800, 1014), MEMBERS):
        label(surface, name, x, y + 48, 17, INK, 750)
        label(surface, "MSSV", x, y + 72, 13, MUTED, 550)
        label(surface, student_id, x + 45, y + 72, 15, MUTED, 750)
