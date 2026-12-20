"""Trình vẽ và hiệu chỉnh. Tọa độ ảnh được tách khỏi kích thước cửa sổ."""

import math

import cv2
import numpy as np
import pygame as pg

from src.compositing.layers import alpha_over
from src.preprocessing.foreground import make_bgra
from src.preprocessing.image_input import load_image
from src.preprocessing.pipeline import WORK_SIZE
from src.rigging.skeleton import BONE_TABLE
from src.samples import mochi
from src.ui.display import bgr_to_surface
from src.ui.editor import DrawingCanvas, JointEditor, MaskEditor, View
from src.ui.studio import (
    ACCENT,
    BG,
    GOLD,
    INK,
    LIGHT,
    LINE,
    MUTED,
    STAGE,
    WHITE,
    Studio,
    box,
    disk,
    font,
    icon,
    image,
    keycap,
    label,
    rule,
)

PAPER = pg.Rect((0, 0), WORK_SIZE)
PAPER.center = STAGE.center
COLORS = (
    "#212522",
    "#D94328",
    "#F18D28",
    "#F6C84B",
    "#74AA5B",
    "#188B81",
    "#1769A0",
    "#5BA7D8",
    "#EB89A0",
    "#945234",
    "#F6BF91",
    "#989D90",
)
ENTER = (pg.K_RETURN, pg.K_KP_ENTER)
OPEN_HINTS = [
    ("O", "Mở hình vẽ trên máy"),
    ("P", "Mở ảnh giấy và lọc bóng"),
    ("Kéo thả", "Thả tệp ảnh vào cửa sổ"),
    ("Esc", "Thoát SketchMotion"),
]
BACK = ("Backspace", "Quay lại bước trước")


def _select_path():
    from tkinter import TclError, Tk, filedialog

    try:
        window = Tk()
        window.withdraw()
        try:
            return filedialog.askopenfilename(
                parent=window,
                title="Chọn hình vẽ",
                filetypes=[("Ảnh", "*.png *.jpg *.jpeg *.bmp *.webp"), ("Tất cả", "*.*")],
            )
        finally:
            window.destroy()
    except TclError as err:
        raise OSError("Không mở được hộp chọn ảnh.") from err


def _open(ui, event):
    try:
        path = event.file if event.type == pg.DROPFILE else _select_path()
        if path:
            drawing = load_image(path)
            if drawing.shape[2] == 4 and not drawing[..., 3].any():
                raise ValueError
            return drawing
    except ImportError:
        ui.notify("Thiếu Tk. Hãy kéo ảnh vào cửa sổ.")
    except (ValueError, OSError, cv2.error):
        ui.notify("Không đọc được hình. Hãy chọn ảnh khác.")
    return None


def welcome(ui):
    ui.start(None)
    s = ui.surface
    x, width = 84, 391
    label(s, "Tạo nhân vật", x - 2, 208, 48, INK, 950)
    s.blit(image("underline.png", (223, 16)), (x + 98, 241))
    choices = [
        ("open", "folder", "Mở hình vẽ", "O"),
        ("draw", "pen", "Vẽ trực tiếp", "Enter"),
        ("photo", "camera", "Mở ảnh chụp bản vẽ", "P"),
    ]
    for idx, (action, symbol, title, shortcut) in enumerate(choices):
        r = pg.Rect(x, 306 + idx * 78, width, 65)
        hot = ui.zone(action, r)
        if idx == 0:
            box(s, r, "#B63618" if hot else ACCENT, 7)
        elif hot:
            box(s, r, LIGHT, 6)
        if idx:
            rule(s, r.bottom + 6, x, x + width)
        fg = WHITE if not idx else INK
        icon(s, symbol, x + 32, r.centery, fg, 24)
        label(s, title, x + 61, r.centery, 19, fg, 750)
        keycap(s, shortcut, r.right - (40 if shortcut == "Enter" else 32), r.centery, not idx)
    icon(s, "drop", x + 12, 587, MUTED, 21)
    label(s, "Hoặc thả ảnh PNG, JPG, WebP vào cửa sổ.", x + 33, 587, 15, MUTED)
    frame = pg.Rect(530, 85, 631, 556)
    r = pg.Rect(725, 645, 252, 48)
    art_hover = ui.zone("cover", frame.inflate(-68, -60))
    hot = ui.zone("sample", r) or art_hover
    s.blit(image("cover.png", frame.size), frame.move(0, -3 if hot else 0))
    if hot:
        box(s, r, LIGHT, 6)
    icon(s, "play", r.x + 23, r.centery, ACCENT, 21)
    label(s, "Dùng mẫu Mochi", r.x + 46, r.centery, 17, INK, 750)
    keycap(s, "M", r.right - 27, r.centery)
    ui.finish(OPEN_HINTS + [("Enter", "Bắt đầu vẽ"), ("M", "Dùng mẫu Mochi")])


def _sheet(s, r):
    box(s, r.inflate(2, 2), WHITE, 1, "#CDCCC2", shadow=True)
    for x, dx in [(r.left - 6, -9), (r.right + 6, 9)]:
        for y, dy in [(r.top - 6, -9), (r.bottom + 6, 9)]:
            pg.draw.line(s, "#A8AA9D", (x, y), (x + dx, y))
            pg.draw.line(s, "#A8AA9D", (x, y), (x, y + dy))


def _brush_controls(ui, y, width, limit):
    s = ui.surface
    label(s, "Cỡ cọ", 892, y, 16, INK, 750)
    label(s, f"{width} px", 1156, y, 16, ACCENT, 750, "midright")
    ui.zone("brush", (892, y + 14, 264, 34))
    x = 902 + round(244 * (width - 1) / (limit - 1))
    box(s, (902, y + 28, 244, 6), LINE, 3)
    if x > 902:
        box(s, (902, y + 28, x - 902, 6), ACCENT, 3)
    disk(s, x, y + 31, 10, ACCENT)
    disk(s, x, y + 31, 5, WHITE)


def _brush_size(pos, limit):
    return 1 + round((limit - 1) * max(0, min(1, (pos[0] - 902) / 244)))


def _history(ui, y):
    for i, (key, name) in enumerate([("undo", "Hoàn tác"), ("redo", "Làm lại")]):
        ui.button(key, (892 + i * 136, y, 128, 44), name, key, "outline", size=15)


class History:
    """Lưu ảnh trước mỗi nét cọ, giới hạn bộ nhớ ở 24 bước."""

    def __init__(self, array):
        self.array = array
        self.past, self.future = [], []

    def mark(self):
        self.past = self.past[-23:] + [self.array.copy()]
        self.future.clear()

    def handle(self, action, key):
        if key in (pg.K_z, pg.K_y):
            action = "undo" if key == pg.K_z else "redo"
        if action not in ("undo", "redo"):
            return False
        src, dest = (self.past, self.future) if action == "undo" else (self.future, self.past)
        if src:
            dest.append(self.array.copy())
            self.array[:] = src.pop()
        return True


def _cursor(ui, radius):
    if STAGE.collidepoint(ui.pointer) and not ui.help:
        ui.cursor = pg.SYSTEM_CURSOR_CROSSHAIR
        pg.draw.circle(ui.surface, INK, ui.pointer, radius + 1, 2)
        pg.draw.circle(ui.surface, WHITE, ui.pointer, radius, 1)


def _draw_tools(ui, canvas, color, size, erase):
    ui.start(0, True)
    s = ui.surface
    _sheet(s, PAPER)
    s.blit(bgr_to_surface(canvas.img), PAPER)
    ui.status("Chuột phải để tẩy nhanh, lăn chuột để đổi cỡ cọ.", "400 × 500 px")
    if PAPER.collidepoint(ui.pointer):
        _cursor(ui, max(2, size // 2))
    ui.sidebar("Vẽ nhân vật", "Vẽ cả người, hai tay dang rộng.")
    ui.button("pen", (892, 243, 127, 48), "Bút vẽ", "pen", "outline", not erase)
    ui.button("erase", (1029, 243, 127, 48), "Tẩy", "erase", "outline", erase)
    _brush_controls(ui, 330, size, 36)
    label(s, "Màu vẽ", 892, 403, 16, INK, 750)
    for i, fill in enumerate(COLORS):
        x, y = 909 + (i % 6) * 46, 442 + (i // 6) * 45
        hot = ui.zone(f"color{i}", (x - 19, y - 19, 38, 38))
        if i == color and not erase or hot:
            disk(s, x, y, 20, fill)
            disk(s, x, y, 18, WHITE)
        disk(s, x, y, 15, fill)
        if i == color and not erase:
            icon(s, "check", x, y, WHITE, 16)
    _history(ui, 526)
    ui.button("clear", (892, 579, 264, 37), "Xóa bản vẽ", "trash", size=15)
    ui.next("Tách nền")
    ui.finish(
        [
            ("Chuột trái", "Vẽ một nét"),
            ("Chuột phải", "Tẩy nhanh"),
            ("Lăn chuột", "Thay đổi cỡ cọ"),
            ("Z / Y", "Hoàn tác hoặc làm lại"),
            ("C", "Xóa bản vẽ"),
            BACK,
            ("Enter", "Xác nhận bản vẽ"),
        ]
    )


def run_drawing_screen(screen):
    return run_input_screen(screen)[0]


def run_input_screen(screen, photo=False, start=False, previous=None):
    drawing, filtered, _ = choose_character(screen, photo, start, previous)
    return drawing, filtered


def choose_character(screen, photo=False, start=True, previous=None):
    """Vẽ, thả tệp hoặc chọn ảnh. Hủy hộp thoại vẫn giữ nguyên bản vẽ."""
    ui = Studio(screen)
    canvas = DrawingCanvas(*WORK_SIZE)
    if previous is not None:
        canvas.img[:] = previous
    history = History(canvas.img)
    clock = pg.time.Clock()
    color, size, erase, tool, last = 0, 6, False, None, None
    while True:
        if start:
            welcome(ui)
        else:
            _draw_tools(ui, canvas, color, size, erase)
        for e, pos, action, key in ui.events():
            if e.type == pg.DROPFILE or key in (pg.K_o, pg.K_p) or action in ("open", "photo"):
                tool = None
                selected = _open(ui, e)
                if selected is not None:
                    return selected, photo or key == pg.K_p or action == "photo", "file"
            elif start:
                if action in ("sample", "cover") or key == pg.K_m:
                    return mochi(), False, "sample"
                if action == "draw" or key in ENTER:
                    start = False
            elif action in ("back", "home") or key == pg.K_BACKSPACE:
                start, tool = True, None
            elif key in ENTER or action == "next":
                if np.any(canvas.img < 255):
                    return canvas.img.copy(), photo, "draw"
                ui.notify("Hãy vẽ một nhân vật trước khi tiếp tục.")
            elif history.handle(action, key):
                tool = None
            elif action == "clear" or key == pg.K_c:
                history.mark()
                canvas.clear()
                tool = None
            elif action in ("pen", "erase"):
                erase = action == "erase"
            elif action and action.startswith("color"):
                color, erase = int(action[5:]), False
            elif e.type == pg.MOUSEWHEEL:
                size = max(1, min(36, size + e.y))
            elif e.type == pg.MOUSEBUTTONDOWN:
                if action == "brush":
                    tool, size = "size", _brush_size(pos, 36)
                elif e.button in (1, 3) and PAPER.collidepoint(pos):
                    history.mark()
                    tool = WHITE if erase or e.button == 3 else COLORS[color]
                    last = (pos[0] - PAPER.x, pos[1] - PAPER.y)
                    canvas.stroke(last, last, size, pg.Color(tool)[:3][::-1])
            elif e.type == pg.MOUSEMOTION and tool:
                if tool == "size":
                    size = _brush_size(pos, 36)
                elif PAPER.collidepoint(pos):
                    p = (pos[0] - PAPER.x, pos[1] - PAPER.y)
                    canvas.stroke(last or p, p, size, pg.Color(tool)[:3][::-1])
                    last = p
                else:
                    last = None
            elif e.type == pg.MOUSEBUTTONUP:
                tool = None
        clock.tick(45)


class ToHome(Exception):
    """Điều hướng về màn hình chọn hình vẽ."""


def _preview(drawing, mask, bg):
    h, w = drawing.shape[:2]
    if bg == 0:
        grid = (np.arange(w)[None, :] // 18 + np.arange(h)[:, None] // 18) % 2
        background = np.array([[250, 251, 251], [227, 229, 229]], np.uint8)[grid]
    else:
        background = np.full((h, w, 3), (46, 46, 43) if bg == 1 else (255, 255, 255), np.uint8)
    return bgr_to_surface(alpha_over(background, make_bgra(drawing, mask)))


def _board(ui, sprite, scale):
    size = tuple(round(v * scale) for v in sprite.get_size())
    rect = pg.Rect((0, 0), size)
    rect.center = STAGE.center
    _sheet(ui.surface, rect)
    ui.surface.blit(pg.transform.smoothscale(sprite, size), rect)
    return rect


def run_mask_screen(screen, drawing, mask, bounds=None, cleaned=None):
    ui, clock = Studio(screen), pg.time.Clock()
    alpha = drawing[..., 3] if drawing.shape[2] == 4 else None
    views = ["Tách nền", "Ảnh gốc"] + (["Sau lọc"] if cleaned is not None else [])
    zooms = (0.5, 1.0, 1.14)
    zoom, radius, mode, bg = 2, 6, 0, 0
    erase, held, prev = False, None, None
    history = History(mask)
    sprite = None
    hints = [
        ("Chuột trái", "Dùng công cụ đã chọn"),
        ("Chuột phải", "Xóa nhanh một vùng"),
        ("Lăn chuột", "Đổi cỡ cọ"),
        ("Tab", "So sánh với ảnh gốc"),
        ("− / +", "Thu nhỏ hoặc phóng to"),
        ("Z / Y", "Hoàn tác hoặc làm lại"),
        BACK,
        ("Enter", "Nhận diện khung xương"),
    ]
    while True:
        ui.start(1, True)
        s = ui.surface
        if sprite is None:
            source = cleaned if mode == 2 else drawing
            sprite = _preview(source, mask if mode == 0 else np.full_like(mask, 255), bg)
        scale = zooms[zoom]
        rect = _board(ui, sprite, scale)
        editor = MaskEditor(mask, scale, rect.x, rect.y, bounds, alpha)
        if rect.collidepoint(ui.pointer) and mode == 0:
            _cursor(ui, max(2, round(radius * scale)))
        ui.status("Tab để đối chiếu với ảnh gốc.", "400 × 500 px", "keys")
        box(s, (31, 108, 145, 42), BG, 6, LINE)
        ui.button("zoomout", (32, 109, 39, 40), symbol="minus")
        label(s, f"{scale:.0%}", 104, 129, 15, INK, 750, "center")
        ui.button("zoomin", (136, 109, 39, 40), symbol="plus")
        ui.sidebar("Tách nền", "Tô phần cần giữ, xóa phần thừa.")
        ui.options(list(range(len(views))), views, 240, mode)
        label(s, "Công cụ chỉnh sửa", 892, 319, 16, INK, 750)
        ui.button("pen", (892, 341, 127, 46), "Tô thêm", "pen", "outline", not erase)
        ui.button("erase", (1029, 341, 127, 46), "Xóa bớt", "erase", "outline", erase)
        _brush_controls(ui, 420, radius, 40)
        label(s, "Nền xem trước", 892, 495, 16, INK, 750)
        ui.options(
            ["grid", "dark", "white"], ["Ô lưới", "Tối", "Sáng"], 515, ("grid", "dark", "white")[bg], 37
        )
        _history(ui, 564)
        ui.next("Tự nhận khớp")
        ui.finish(hints)
        for e, pos, action, key in ui.events():
            if action == "home":
                raise ToHome
            if key in ENTER or action == "next":
                if min(cv2.boundingRect(mask)[2:]) >= 2:
                    return mask
                ui.notify("Hãy tô đủ vùng nhân vật để dựng xương.")
            elif key == pg.K_BACKSPACE or action == "back":
                return None
            elif history.handle(action, key):
                mode, held, sprite = 0, None, None
            elif action in ("pen", "erase"):
                erase, mode, sprite = action == "erase", 0, None
            elif isinstance(action, int) or key == pg.K_TAB:
                mode = (mode + 1) % len(views) if key == pg.K_TAB else action
                sprite, held = None, None
            elif action in ("grid", "dark", "white"):
                bg = ("grid", "dark", "white").index(action)
                sprite = None
            elif key in (pg.K_MINUS, pg.K_KP_MINUS, pg.K_EQUALS, pg.K_PLUS, pg.K_KP_PLUS) or action in (
                "zoomin",
                "zoomout",
            ):
                delta = -1 if key in (pg.K_MINUS, pg.K_KP_MINUS) or action == "zoomout" else 1
                zoom = min(len(zooms) - 1, max(0, zoom + delta))
                held = None
                # Các sự kiện trong cùng lượt đã dùng ngay phép đổi mới.
                scale = zooms[zoom]
                rect.size = tuple(round(v * scale) for v in drawing.shape[1::-1])
                rect.center = STAGE.center
                editor = MaskEditor(mask, scale, rect.x, rect.y, bounds, alpha)
            elif e.type == pg.MOUSEWHEEL:
                radius = max(1, min(40, radius + e.y))
            elif e.type == pg.MOUSEBUTTONDOWN:
                if action == "brush":
                    held, radius = "size", _brush_size(pos, 40)
                elif e.button in (1, 3) and rect.collidepoint(pos):
                    history.mark()
                    mode, sprite = 0, None
                    held, prev = ("erase" if e.button == 3 or erase else "paint"), None
                    if editor.paint(*pos, radius=radius, add=held == "paint"):
                        prev = pos
            elif e.type == pg.MOUSEMOTION and held:
                if held == "size":
                    radius = _brush_size(pos, 40)
                else:
                    painted = editor.paint(*pos, radius=radius, add=held == "paint", previous=prev)
                    prev, sprite = pos if painted else None, None
            elif e.type == pg.MOUSEBUTTONUP:
                held, prev = None, None
        clock.tick(45)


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


def _skeleton(ui, editor, flagged):
    s = ui.surface
    pts = {k: tuple(round(v) for v in editor.view.to_screen(*xy)) for k, xy in editor.joints.items()}
    hover = min(pts, key=lambda k: math.dist(pts[k], ui.pointer))
    current = editor.selected or (hover if math.dist(pts[hover], ui.pointer) < 16 else None)
    edges = [(a, b) for _, a, b, *_ in BONE_TABLE]
    edges += [
        (a, b + "_" + side) for a, b in (("neck", "shoulder"), ("hip", "hip")) for side in ("l", "r")
    ]
    for color, thick in [(INK, 5), ("#79E2C0", 3)]:
        for a, b in edges:
            pg.draw.line(s, color, pts[a], pts[b], thick)
    for name, (x, y) in pts.items():
        radius = 10 if name == current else 7
        disk(s, x, y, radius + 2, INK)
        disk(s, x, y, radius, WHITE)
        disk(s, x, y, radius - 2, GOLD if name in flagged else ACCENT if name == current else INK)
    if current:
        ui.cursor = pg.SYSTEM_CURSOR_SIZEALL
        x, y = pts[current]
        title = joint_label(current)
        w = font(15, 750).size(title)[0] + 26
        box(s, (x + 16, y - 18, w, 36), INK, 5)
        label(s, title, x + 29, y, 15, WHITE, 750)


def run_joint_screen(screen, drawing, mask, joints, estimate=None):
    ui, clock = Studio(screen), pg.time.Clock()
    if mask is None:
        mask = np.full(drawing.shape[:2], 255, np.uint8)
    sprite = _preview(drawing, mask, 2)
    scale = 1.14
    view = View(
        scale,
        STAGE.centerx - round(drawing.shape[1] * scale) // 2,
        STAGE.centery - round(drawing.shape[0] * scale) // 2,
    )
    editor = JointEditor(joints, view)
    flagged = (
        {k for k in estimate.uncertain if tuple(joints[k]) == tuple(estimate.joints[k])}
        if estimate
        else set()
    )
    method = estimate.method if estimate else "Mặt nạ"
    visible = True
    while True:
        ui.start(2, True)
        s = ui.surface
        rect = _board(ui, sprite, scale)
        if visible:
            _skeleton(ui, editor, flagged)
        ui.sidebar("Khung xương", "Kéo từng điểm để chỉnh vị trí khớp.")
        ui.status("Rê chuột lên một điểm để xem tên khớp.", "400 × 500 px")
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
            label(s, joint_label(min(flagged)) + ("…" if len(flagged) > 1 else ""), 924, 457, 14, MUTED)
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
                ("H", "Ẩn hoặc hiện khung xương"),
                ("R", "Trở về vị trí gợi ý"),
                BACK,
                ("Enter", "Bắt đầu điều khiển"),
            ]
        )
        for e, pos, action, key in ui.events():
            if action == "home":
                raise ToHome
            if key in ENTER or action == "next":
                if any(editor.joints[a] == editor.joints[b] for _, a, b, *_ in BONE_TABLE):
                    ui.notify("Hãy tách hai khớp đang trùng nhau.")
                    visible = True
                else:
                    return editor.result()
            elif key == pg.K_BACKSPACE or action == "back":
                return None
            elif key == pg.K_h or action == "hide":
                visible = not visible
            elif key == pg.K_r or action == "reset":
                editor = JointEditor(estimate.joints if estimate else joints, view)
                flagged = set(estimate.uncertain) if estimate else set()
                visible = True
            elif visible and e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                editor.press(*pos)
            elif visible and e.type == pg.MOUSEMOTION and e.buttons[0] and rect.collidepoint(pos):
                editor.drag(*pos)
                if editor.selected is not None:
                    flagged.discard(editor.selected)
            elif e.type == pg.MOUSEBUTTONUP:
                editor.release()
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
