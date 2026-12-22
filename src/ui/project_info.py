"""Thông tin trên bìa đồ án, hiển thị tại trang chủ SketchMotion."""

import pygame as pg

from src.ui.studio import ACCENT, INK, LINE, MUTED, SIZE, label, rule

TITLE_LINES = (
    "Ứng dụng xử lý ảnh số trong hoạt họa hình vẽ 2D",
    "theo chuyển động người dùng thời gian thực",
)
MEMBERS = (
    ("Nguyễn Quang Vinh", "24110385"),
    ("Nguyễn Minh Huân", "24110220"),
    ("Ung Văn Trí", "24110361"),
)
PANEL = pg.Rect(0, 616, SIZE[0], SIZE[1] - 616)


def draw_project_info(surface):
    """Đặt tên đề tài và danh sách nhóm cạnh nhau dưới vùng chọn nhân vật."""
    pg.draw.rect(surface, "#F0EFE8", PANEL)
    rule(surface, PANEL.top, 0, PANEL.right)
    pg.draw.line(surface, LINE, (706, 640), (706, 744))
    label(surface, "ĐỀ TÀI MÔN XỬ LÝ ẢNH SỐ", 84, 654, 14, ACCENT, 950)
    for i, line in enumerate(TITLE_LINES):
        label(surface, line, 84, 691 + i * 30, 21, INK, 750)

    label(surface, "THÀNH VIÊN NHÓM 6", 758, 647, 14, ACCENT, 950)
    label(surface, "MSSV", 1116, 647, 14, MUTED, 750, "midright")
    for i, (name, student_id) in enumerate(MEMBERS):
        y = 679 + i * 29
        label(surface, name, 758, y, 17, INK, 750)
        label(surface, student_id, 1116, y, 17, INK, 550, "midright")
