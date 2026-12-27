"""Sửa lớp chuyển động của từng điểm ảnh mà không thay đổi mặt nạ toàn thân."""

import cv2
import numpy as np
import pygame as pg

from src.character.background_removal import make_rgba
from src.editor.controls import (
    ENTER,
    History,
    ToHome,
    board,
    brush_controls,
    brush_size,
    cursor,
    edit_events,
    history_buttons,
    preview,
)
from src.rigging.body_parts import PART_NAMES, part_owners
from src.rigging.skeleton import Skeleton
from src.ui.studio import INK, WHITE, Studio, box, disk, label

# _l là bên trái ảnh, tương ứng bên phải cơ thể khi nhìn chính diện.
PARTS = {
    "torso": ("Thân áo", "#EC8B26"),
    "head": ("Đầu", "#BF6CB4"),
    "upper_arm_l": ("Bắp tay P", "#2182C2"),
    "upper_arm_r": ("Bắp tay T", "#269369"),
    "forearm_l": ("Cẳng tay P", "#56BDF3"),
    "forearm_r": ("Cẳng tay T", "#62DDA0"),
    "thigh_l": ("Đùi P", "#7154BC"),
    "thigh_r": ("Đùi T", "#D54B51"),
    "shin_l": ("Cẳng chân P", "#AB90EE"),
    "shin_r": ("Cẳng chân T", "#FF9393"),
}
PALETTE = np.array(
    [pg.Color(PARTS[name][1])[:3][::-1] for name in PART_NAMES], np.uint8
)


def _overlay(drawing, mask, automatic, edits, isolated):
    owner = np.where(edits > 0, edits - 1, automatic)
    if isolated is not None:
        return preview(drawing, np.where(owner == isolated, mask, 0), 0)
    tinted = drawing.copy()
    tinted[..., :3] = cv2.addWeighted(drawing[..., :3], 0.46, PALETTE[owner], 0.54, 0)
    line = np.zeros_like(mask, bool)
    line[1:] |= (owner[1:] != owner[:-1]) & (mask[:-1] > 0)
    line[:, 1:] |= (owner[:, 1:] != owner[:, :-1]) & (mask[:, :-1] > 0)
    tinted[line, :3] = 255
    return preview(tinted, mask, 0)


def edit_parts(screen, drawing, mask, joints, edits, *, pending=False):
    ui, clock = Studio(screen), pg.time.Clock()
    automatic, _ = part_owners(make_rgba(drawing, mask), Skeleton(joints))
    draft = edits.copy()
    history = History(draft)
    selected, radius, scale = 0, 6, 1.14
    held = previous = sprite = None
    solo = False
    while True:
        ui.start(2, True)
        if sprite is None:
            sprite = _overlay(
                drawing, mask, automatic, draft, selected if solo else None
            )
        rect = board(ui, sprite, scale)
        if rect.collidepoint(ui.pointer):
            cursor(ui, max(2, round(radius * scale)))
        ui.sidebar("Sửa đường cắt", "P là phải, T là trái của nhân vật.")
        for i, (name, (title, color)) in enumerate(PARTS.items()):
            code = PART_NAMES.index(name)
            r = pg.Rect(892 + i % 2 * 136, 216 + i // 2 * 43, 128, 37)
            hot = ui.zone(name, r)
            active = selected == code
            box(ui.surface, r, INK if active else WHITE, 5, INK if hot else "#D7D6CD")
            disk(ui.surface, r.x + 15, r.centery, 6, color)
            label(
                ui.surface,
                title,
                r.x + 28,
                r.centery,
                14,
                WHITE if active else INK,
                750,
            )
        brush_controls(ui, 451, radius, 24)
        ui.button(
            "solo",
            (892, 505, 264, 40),
            "Xem tất cả" if solo else "Xem riêng bộ phận",
            "eye",
            "outline",
            solo,
            15,
        )
        history_buttons(ui, 558)
        ui.button(
            "reset", (32, 108, 144, 42), "Cắt tự động", "restart", "outline", size=14
        )
        ui.next("Áp dụng")
        ui.status(
            "Chuột trái tô bộ phận  ·  Chuột phải trả về tự động  ·  Lăn chuột đổi cỡ cọ",
            PARTS[PART_NAMES[selected]][0],
        )
        ui.finish(
            [
                ("Chuột trái", "Gán vùng tô cho bộ phận đang chọn"),
                ("Chuột phải", "Trả vùng tô về đường cắt tự động"),
                ("Lăn chuột", "Đổi cỡ cọ"),
                ("Phím cách", "Xem riêng lớp trước khi đệm khớp"),
                ("Z / Y", "Hoàn tác hoặc làm lại"),
                ("R", "Xóa tất cả nét sửa đường cắt"),
                ("Backspace", "Hủy các thay đổi vừa tô"),
                ("Enter", "Áp dụng và về khung xương"),
            ]
        )
        for event, pos, action, key in edit_events(
            ui, lambda: not np.array_equal(draft, edits), back_discards=True, pending=pending
        ):
            if action == "home":
                raise ToHome
            if key in ENTER or action == "next":
                edits[:] = draft
                return
            if key == pg.K_BACKSPACE or action == "back":
                return
            if event.type in (
                pg.MOUSEBUTTONUP,
                pg.MOUSEBUTTONDOWN,
                pg.WINDOWFOCUSLOST,
                pg.KEYDOWN,
            ):
                held = previous = None
            if history.handle(action, key):
                sprite = None
            elif key == pg.K_r or action == "reset":
                history.mark()
                draft.fill(0)
                sprite = None
            elif key == pg.K_SPACE or action == "solo":
                solo, sprite = not solo, None
            elif action in PARTS:
                selected, sprite = PART_NAMES.index(action), None
            elif event.type == pg.MOUSEWHEEL:
                radius = int(np.clip(radius + event.y, 1, 24))
                continue
            elif event.type == pg.MOUSEBUTTONDOWN and event.button in (1, 3):
                if action == "brush":
                    held = "size"
                elif rect.collidepoint(pos):
                    history.mark()
                    held, previous = event.button, None
            elif event.type == pg.MOUSEMOTION and held:
                if not event.buttons[2 if held == 3 else 0]:
                    held = previous = None
            else:
                continue
            if held == "size":
                radius = brush_size(pos, 24)
            elif held and rect.collidepoint(pos):
                point = (int((pos[0] - rect.x) / scale), int((pos[1] - rect.y) / scale))
                cv2.line(
                    draft,
                    previous or point,
                    point,
                    selected + 1 if held == 1 else 0,
                    2 * radius,
                )
                draft[mask == 0] = 0
                previous, sprite = point, None
            else:
                previous = None
        clock.tick(45)
