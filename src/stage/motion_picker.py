"""Danh sách động tác mẫu với hình minh họa từ chính góc xương đang phát."""

import pygame as pg

from src.motion.presets import SPEEDS
from src.ui.studio import (
    ACCENT,
    BG,
    INK,
    LIGHT,
    LINE,
    MUTED,
    WHITE,
    box,
    disk,
    icon,
    label,
    rule,
)


def motion_controls(ui, preset):
    s = ui.surface
    label(s, "Động tác mẫu", 892, 119, 20, INK, 950)
    speed = f"{preset.speed:g}×".replace(".", ",")
    ui.button("speed", (1086, 102, 70, 34), speed, kind="outline", size=15)
    ui.button("previous_motion", (892, 150, 36, 42), symbol="back", kind="outline")
    ui.button("next_motion", (1120, 150, 36, 42), symbol="right", kind="outline")
    hot = ui.button("motions", (934, 150, 180, 42), kind="outline")
    label(s, preset.choices[preset.selected], 1015, 171, 15, INK, 750, "center", 138)
    pg.draw.lines(s, ACCENT if hot else MUTED, False, [(1092, 169), (1097, 174), (1102, 169)], 2)
    rule(s, 211)
    rule(s, 626)


def _figure(surface, app, preset, name, x, y, color):
    t = pg.time.get_ticks() / 1000
    angles, root = preset.pose(app, name, t)
    joints, _ = app.skel.pose(angles, root)
    height = max(1, app.skel.rest["ankle_l"][1] - app.skel.rest["head_top"][1])
    scale = 46 / height
    shift = max(-6, min(6, (root[0] - app.root0[0]) * scale))
    points = {}
    for key, (px, py) in joints.items():
        points[key] = (round(x + shift + (px - root[0]) * scale), round(y + (py - app.root0[1]) * scale))
    for bone in app.skel.bones:
        if bone["name"] != "head":
            pg.draw.line(surface, color, points[bone["start"]], points[bone["end"]], 3)
    for part in ("shoulder", "hip"):
        pg.draw.line(surface, color, points[part + "_l"], points[part + "_r"], 3)
    nx, ny = points["neck"]
    hx, hy = points["head_top"]
    disk(surface, (nx + hx) // 2, (ny + hy) // 2, 6, color)


MOTION_DIALOG = pg.Rect(65, 137, 718, 526)


def draw_motion_list(ui, app, preset):
    s = ui.surface
    ui.controls.clear()
    box(s, s.get_rect(), "#151B1678", 0)
    box(s, MOTION_DIALOG, BG, 12, shadow=True)
    label(s, "Chọn động tác", 93, 183, 25, INK, 950)
    ui.button("close_motions", (717, 161, 42, 42), symbol="close")
    ui.button("pick_auto", (516, 163, 185, 40), "Phát lần lượt", "play", "outline", preset.selected == "auto")
    for i, name in enumerate(preset.sequence):
        r = pg.Rect(93 + (i % 3) * 224, 228 + (i // 3) * 96, 214, 84)
        hot = ui.zone("pick_" + name, r)
        active = preset.selected == name
        box(s, r, "#FAE9DF" if active else LIGHT if hot else WHITE, 8, ACCENT if active else LINE)
        color = ACCENT if active or hot else INK
        s.set_clip((r.x + 2, r.y + 2, 63, r.h - 4))
        _figure(s, app, preset, name, r.x + 37, r.y + 53, color)
        s.set_clip(None)
        label(s, preset.choices[name], r.x + 69, r.centery, 15, color, 750, limit=137)
        if active:
            icon(s, "check", r.right - 15, r.y + 14, ACCENT, 15)
    label(s, "Chọn một bài để lặp lại  ·  Esc để đóng", 93, 631, 14, MUTED)


def change_speed(preset, t):
    # Đổi tốc độ quanh tư thế hiện tại, không tua lại từ đầu.
    local = t * preset.speed
    preset.speed = SPEEDS[(SPEEDS.index(preset.speed) + 1) % len(SPEEDS)]
    return local / preset.speed
