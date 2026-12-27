"""Hiện kết quả nhận diện, kéo khớp và xác nhận bộ xương."""

import math

import numpy as np
import pygame as pg

from src.editor.canvas import JointEditor, View
from src.editor.controls import (
    BACK,
    ENTER,
    History,
    ToHome,
    board,
    edit_events,
    preview,
)
from src.editor.part_editor import edit_parts
from src.rigging.skeleton import BONE_TABLE
from src.ui.studio import (
    ACCENT,
    BG,
    GOLD,
    INK,
    MUTED,
    STAGE,
    WHITE,
    Studio,
    box,
    disk,
    font,
    icon,
    label,
    rule,
)

JOINTS = {
    "hip": "Hông",
    "neck": "Cổ",
    "head_top": "Đỉnh đầu",
    "shoulder": "Vai",
    "elbow": "Khuỷu tay",
    "wrist": "Cổ tay",
    "knee": "Đầu gối",
    "ankle": "Cổ chân",
}


def joint_label(name):
    if name in JOINTS:
        return JOINTS[name]
    bone, suffix = name.rsplit("_", 1)
    return JOINTS[bone] + (" phải" if suffix == "l" else " trái")


OFFSETS = {pg.K_LEFT: (-1, 0), pg.K_RIGHT: (1, 0), pg.K_UP: (0, -1), pg.K_DOWN: (0, 1)}


def _skeleton(ui, editor, flagged, focus):
    s = ui.surface
    pts = {k: tuple(round(v) for v in editor.view.to_screen(*xy)) for k, xy in editor.joints.items()}
    hover = min(pts, key=lambda k: math.dist(pts[k], ui.pointer))
    current = editor.selected or focus or (hover if math.dist(pts[hover], ui.pointer) < 16 else None)
    edges = [(a, b) for _, a, b, *_ in BONE_TABLE]
    edges += [(a, b + "_" + side) for a, b in (("neck", "shoulder"), ("hip", "hip")) for side in ("l", "r")]
    for color, thick in [(INK, 5), ("#79E2C0", 3)]:
        for a, b in edges:
            pg.draw.line(s, color, pts[a], pts[b], thick)
    for name, (x, y) in pts.items():
        radius = 10 if name == current else 7
        disk(s, x, y, radius + 2, INK)
        disk(s, x, y, radius, WHITE)
        disk(s, x, y, radius - 2, GOLD if name in flagged else ACCENT if name == current else INK)
    if current:
        if not focus or editor.selected:
            ui.cursor = pg.SYSTEM_CURSOR_SIZEALL
        x, y = pts[current]
        title = joint_label(current)
        w = font(15, 750).size(title)[0] + 26
        box(s, (x + 16, y - 18, w, 36), INK, 5)
        label(s, title, x + 29, y, 15, WHITE, 750)


def run_joint_screen(screen, drawing, mask, joints, estimate=None, *, part_edits=None, pending=False):
    ui, clock = Studio(screen), pg.time.Clock()
    if mask is None:
        mask = np.full(drawing.shape[:2], 255, np.uint8)
    sprite = preview(drawing, mask, 2)
    scale = 1.14
    view = View(
        scale,
        STAGE.centerx - round(drawing.shape[1] * scale) // 2,
        STAGE.centery - round(drawing.shape[0] * scale) // 2,
    )
    editor = JointEditor(joints, view)
    initial = editor.joints.copy()
    cuts = part_edits.copy() if part_edits is not None else None

    def dirty():
        return pending or editor.joints != initial or not np.array_equal(cuts, part_edits)

    history = History(editor.joints)
    uncertain = estimate.uncertain if estimate else ()
    order = list(dict.fromkeys([*uncertain, *joints]))
    focus = None
    dragging = False
    method = estimate.method if estimate else "Mặt nạ"
    visible = True
    while True:
        flagged = [k for k in uncertain if editor.joints[k] == tuple(estimate.joints[k])]
        ui.start(2, True)
        s = ui.surface
        rect = board(ui, sprite, scale)
        if part_edits is not None:
            ui.button("parts", (30, 108, 155, 44), "Sửa đường cắt", "pen", "outline",
                      bool(part_edits.any()), 14)
        if visible:
            _skeleton(ui, editor, flagged, focus)
        ui.sidebar("Khung xương", "Kéo từng điểm để chỉnh vị trí khớp.")
        ui.status("Tab chọn khớp  ·  Mũi tên để dịch  ·  Z / Y hoàn tác, làm lại", "400 × 500 px", "keys")
        label(s, "Nguồn gợi ý", 892, 239, 15, MUTED)
        label(s, method, 1156, 239, 16, INK, 750, "midright")
        label(
            s,
            estimate.note if estimate else "Ước lượng theo đường viền",
            892,
            274,
            14,
            INK,
            550,
            limit=264,
        )
        rule(s, 309)
        disk(s, 902, 350, 7, INK)
        disk(s, 902, 350, 4, BG)
        label(s, "Điểm khớp", 924, 350, 16, INK, 750)
        label(s, len(joints), 1156, 350, 16, INK, 750, "midright")
        pg.draw.line(s, "#238363", (894, 394), (911, 386), 3)
        label(s, "Xương", 924, 390, 16, INK, 750)
        label(s, len(BONE_TABLE), 1156, 390, 16, INK, 750, "midright")
        if flagged:
            disk(s, 902, 430, 7, GOLD)
            label(s, "Cần kiểm tra", 924, 430, 16, INK, 750)
            label(s, len(flagged), 1156, 430, 16, INK, 750, "midright")
            label(s, joint_label(flagged[0]) + ("…" if len(flagged) > 1 else ""), 924, 457, 14, MUTED)
        ui.button(
            "hide",
            (892, 496, 264, 46),
            "Ẩn khung xương" if visible else "Hiện khung xương",
            "eye",
            "outline",
        )
        ui.button("reset", (892, 552, 264, 46), "Đặt lại các khớp", "restart", "outline")
        ui.next("Vào sân khấu")
        ui.finish(
            [
                ("Rê chuột", "Xem tên khớp"),
                ("Kéo thả", "Đổi vị trí khớp"),
                ("Tab", "Chọn khớp, ưu tiên các điểm cam"),
                ("Mũi tên", "Dịch 1 px, giữ Shift để dịch 5 px"),
                ("Z / Y", "Hoàn tác hoặc làm lại"),
                ("H", "Ẩn hoặc hiện khung xương"),
                ("C", "Xem và sửa đường cắt bộ phận"),
                ("R", "Trở về vị trí gợi ý"),
                BACK,
                ("Enter", "Bắt đầu điều khiển"),
            ]
        )
        for e, pos, action, key in edit_events(ui, dirty):
            if action == "home":
                raise ToHome
            if key in ENTER or action == "next":
                if any(editor.joints[a] == editor.joints[b] for _, a, b, *_ in BONE_TABLE):
                    ui.notify("Hãy tách hai khớp đang trùng nhau.")
                    visible = True
                else:
                    return editor.result()
            elif key == pg.K_BACKSPACE or action == "back":
                joints.update(editor.result())
                return None
            elif part_edits is not None and (key == pg.K_c or action == "parts"):
                editor.release()
                dragging = False
                edit_parts(screen, drawing, mask, editor.joints, part_edits, pending=dirty())
            elif history.handle(action, key):
                editor.release()
                visible, dragging = True, False
            elif key == pg.K_TAB:
                offset = -1 if getattr(e, "mod", 0) & pg.KMOD_SHIFT else 1
                index = order.index(focus) + offset if focus else (0 if offset > 0 else -1)
                focus, visible = order[index % len(order)], True
            elif visible and focus and key in OFFSETS:
                x, y = editor.joints[focus]
                dx, dy = OFFSETS[key]
                step = 5 if getattr(e, "mod", 0) & pg.KMOD_SHIFT else 1
                history.mark()
                editor.joints[focus] = (
                    max(0, min(drawing.shape[1] - 1, x + step * dx)),
                    max(0, min(drawing.shape[0] - 1, y + step * dy)),
                )
            elif key == pg.K_h or action == "hide":
                visible = not visible
            elif key == pg.K_r or action == "reset":
                history.mark()
                editor.joints.update(JointEditor(estimate.joints if estimate else joints).result())
                editor.release()
                visible, focus, dragging = True, None, False
            elif visible and e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                focus, dragging = editor.press(*pos), False
            elif visible and e.type == pg.MOUSEMOTION and e.buttons[0] and rect.collidepoint(pos):
                if editor.selected and not dragging:
                    history.mark()
                    dragging = True
                editor.drag(*pos)
            elif e.type == pg.MOUSEMOTION and not e.buttons[0]:
                focus = None
            elif e.type in (pg.MOUSEBUTTONUP, pg.WINDOWFOCUSLOST):
                editor.release()
                dragging = False
        clock.tick(45)


def show_detection(screen):
    """Hiển thị trạng thái trước lần khởi tạo mô hình trên CPU."""
    ui = Studio(screen)
    ui.start(2)
    ui.sidebar("Khung xương", "Bạn có thể chỉnh từng khớp sau đó.")
    icon(ui.surface, "rig", 428, 338, ACCENT, 50)
    label(ui.surface, "Đang xác định vị trí khớp…", 428, 406, 26, INK, 950, "center")
    label(ui.surface, "Ảnh được xử lý trên máy của bạn", 428, 448, 17, MUTED, 550, "center")
    ui.finish()
    pg.event.pump()
