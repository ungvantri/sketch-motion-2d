"""Nút quay, thời lượng video và đường dẫn đến thư mục xuất."""

import os

import pygame as pg

from src.paths import VIDEOS
from src.ui.studio import ACCENT, BG, INK, LIGHT, WHITE, box, disk, label


def draw_record_button(ui, recorder):
    s = ui.surface
    bounds = pg.Rect(598, 729, 184, 34)
    hot = ui.zone("record", bounds)
    if recorder.active:
        seconds = int(recorder.frames / recorder.fps)
        box(s, bounds, "#AF331A" if hot else ACCENT, 6)
        box(s, (611, 740, 12, 12), WHITE, 2)
        label(s, "Dừng & lưu", 632, 746, 14, WHITE, 750)
        label(s, f"{seconds // 60:02d}:{seconds % 60:02d}", 771, 746, 14, WHITE, 750, "midright")
    else:
        box(s, bounds, LIGHT if hot else BG, 6, "#CECEC4")
        disk(s, 617, 746, 6, ACCENT)
        label(s, "Quay MP4", 634, 746, 14, INK, 750)
        box(s, (746, 735, 24, 22), LIGHT, 4)
        label(s, "R", 758, 746, 13, INK, 750, "center")
    ui.button("videos", (789, 729, 36, 34), symbol="folder", kind="outline")


def toggle_recording(recorder, ui):
    try:
        if recorder.active:
            path = recorder.stop()
            ui.notify(
                f"Đã lưu vào outputs/videos/{path.name}"
                if path
                else "Chưa có khung hình để lưu."
            )
        else:
            recorder.start()
    except (ValueError, OSError) as error:
        ui.notify(f"Không thể quay MP4. {error}")


def open_videos(ui):
    try:
        VIDEOS.mkdir(exist_ok=True, parents=True)
        if hasattr(os, "startfile"):
            os.startfile(VIDEOS)
        else:
            ui.notify(str(VIDEOS))
    except OSError:
        ui.notify("Video được lưu trong outputs/videos.")
