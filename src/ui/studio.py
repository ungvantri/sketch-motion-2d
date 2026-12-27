"""Bố cục và điều khiển PyGame dùng chung. Mọi kích thước ở đây là pixel thiết kế."""

from functools import lru_cache
from pathlib import Path

import pygame as pg

from src.paths import UI

WORK_WIDTH, WORK_HEIGHT = 1200, 768
SIZE = (WORK_WIDTH + 304, WORK_HEIGHT)
STAGE = pg.Rect(24, 100, 800, 600)
INK = "#20231F"
MUTED = "#646660"
ACCENT = "#CE4122"
LIGHT = "#EEEDE6"
BG = "#F8F7F2"
DESK = "#EAE9E2"
LINE = "#DADAD1"
WHITE = "#FFFFFF"
GOLD = "#FF9C26"
WEIGHTS = {550: "Regular", 750: "SemiBold", 950: "ExtraBold", 990: "BlackItalic"}


@lru_cache(maxsize=48)
def font(size, weight=550):
    return pg.font.Font(UI / "fonts" / f"BeVietnamPro-{WEIGHTS[weight]}.ttf", size)


@lru_cache(maxsize=320)
def _glyph(value, size, color, weight):
    return font(size, weight).render(value, True, color)


def label(
    surface, value, x, y, size=17, color=INK, weight=550, anchor="midleft", limit=None
):
    """Căn chữ theo tâm chiều cao. Thu nhỏ khi tên tệp hoặc phông vượt giới hạn."""
    value = str(value)
    while limit and size > 12 and font(size, weight).size(value)[0] > limit:
        size -= 1
    glyph = _glyph(value, size, color, weight)
    rect = glyph.get_rect(**{anchor: (round(x), round(y))})
    surface.blit(glyph, rect)
    return rect


@lru_cache(maxsize=100)
def image(path, size=None):
    art = pg.image.load(str(UI / Path(path))).convert_alpha()
    return pg.transform.smoothscale(art, size) if size else art


@lru_cache(maxsize=160)
def tinted(name, color, size):
    result = image(f"icons/{name}.png", (size, size)).copy()
    result.fill(color, special_flags=pg.BLEND_RGBA_MULT)
    return result


def icon(s, name, x, y, color=INK, size=22):
    sprite = tinted(name, color, size)
    s.blit(sprite, sprite.get_rect(center=(round(x), round(y))))


@lru_cache(maxsize=128)
def _panel(size, color, radius, border):
    factor = 3 if max(size) < 520 else 1
    surf = pg.Surface(tuple(v * factor for v in size), pg.SRCALPHA)
    surf.fill((*pg.Color(border or color)[:3], 0))
    pg.draw.rect(surf, color, surf.get_rect(), border_radius=radius * factor)
    if border:
        pg.draw.rect(
            surf, border, surf.get_rect(), factor, border_radius=radius * factor
        )
    return pg.transform.smoothscale(surf, size) if factor > 1 else surf


def box(s, rect, color=WHITE, radius=6, border=None, shadow=False):
    r = pg.Rect(rect)
    if shadow:
        s.blit(_panel(r.size, "#3832220C", radius, None), r.move(0, 4))
        s.blit(_panel(r.size, "#38322208", radius, None), r.move(0, 2))
    s.blit(_panel(r.size, color, radius, border), r)
    return r


def disk(s, x, y, r, color):
    box(s, (x - r, y - r, 2 * r, 2 * r), color, r)


def keycap(s, key, x, y, dark=False):
    width = max(26, font(13, 750).size(key)[0] + 14)
    box(
        s,
        (x - width // 2, y - 13, width, 26),
        "#ADB3AA32" if dark else "#F2F1EB",
        5,
        "#FFFFFF7D" if dark else "#D4D4CA",
    )
    label(s, key, x, y, 13, WHITE if dark else MUTED, 750, "center")


def rule(s, y, x=892, end=1156):
    pg.draw.line(s, LINE, (x, y), (end, y))


def _work_area(s):
    pg.draw.rect(s, DESK, (0, 77, 848, 647))
    pg.draw.line(s, LINE, (848, 77), (848, 724))
    rule(s, 724, 0, WORK_WIDTH)


def window():
    pg.init()
    dw, dh = pg.display.get_desktop_sizes()[0]
    scale = min(1.0, (dw - 40) / SIZE[0], (dh - 94) / SIZE[1])
    size = tuple(round(v * scale) for v in SIZE)
    pg.display.set_caption("SketchMotion")
    screen = pg.display.set_mode(size, pg.RESIZABLE)
    pg.display.set_icon(image("mark.png", (48, 43)))
    return screen


def clear_cache():
    font.cache_clear()
    _glyph.cache_clear()
    image.cache_clear()
    tinted.cache_clear()


class Studio:
    """Một khung logic cố định và một phép đổi chung cho con trỏ, hình và nút."""

    def __init__(self, screen):
        self.screen = screen
        self.surface = pg.Surface(SIZE)
        self._scaled = None
        self.controls = {}
        self.help = False
        self.message = ""
        self.until = 0
        self.pointer = (-1, -1)
        self.cursor = pg.SYSTEM_CURSOR_ARROW
        self._last_cursor = None
        self._system_cursors = pg.display.get_driver() != "dummy"

    @property
    def viewport(self):
        return pg.Rect((0, 0), SIZE).fit(self.screen.get_rect())

    def point(self, pos):
        r = self.viewport
        return (
            round((pos[0] - r.x) * SIZE[0] / max(1, r.w)),
            round((pos[1] - r.y) * SIZE[1] / max(1, r.h)),
        )

    def notify(self, text):
        self.message, self.until = text, pg.time.get_ticks() + 2600

    def hit(self, pos):
        if self.help:
            return "help"
        return next(
            (name for name, rect in self.controls.items() if rect.collidepoint(pos)),
            None,
        )

    def zone(self, key, rect):
        self.controls[key] = pg.Rect(rect)
        return not self.help and self.controls[key].collidepoint(self.pointer)

    def start(self, step, can_home=False):
        self.pointer = self.point(pg.mouse.get_pos())
        self.cursor = pg.SYSTEM_CURSOR_ARROW
        self.controls.clear()
        s = self.surface
        self.step = step
        s.fill(BG)
        pad = 32 if step is not None else 62
        middle = 38 if step is not None else 53
        home = can_home and self.zone("logo", (pad - 6, middle - 24, 246, 48))
        s.blit(image("mark.png", (47, 42)), (pad, middle - 21))
        label(s, "SketchMotion", pad + 55, middle, 25, ACCENT if home else INK, 990)
        help_x = WORK_WIDTH - pad - 120
        if can_home:
            self.button(
                "home",
                (help_x - 136, middle - 20, 116, 40),
                "Trang chủ",
                "home",
                "outline",
                size=14,
            )
        hot = self.zone("help", (help_x - 7, middle - 20, 135, 40))
        icon(s, "keys", help_x + 8, middle, ACCENT if hot else INK, 20)
        label(s, "Phím tắt", help_x + 26, middle, 14, ACCENT if hot else INK, 750)
        keycap(s, "F1", help_x + 104, middle)
        if step is None:
            return
        _work_area(s)
        rule(s, 76, 0, WORK_WIDTH)
        for i, (x, title) in enumerate(
            [
                (333, "Nhân vật"),
                (475, "Tách nền"),
                (615, "Khung xương"),
                (791, "Sân khấu"),
            ]
        ):
            active = step == i
            if i < step:
                icon(s, "check", x + 8, middle, MUTED, 17)
            else:
                label(s, f"0{i + 1}", x, middle, 13, ACCENT if active else MUTED, 750)
            r = label(
                s,
                title,
                x + 27,
                middle,
                15,
                INK if active else MUTED,
                750 if active else 550,
            )
            if active:
                pg.draw.line(s, ACCENT, (x, 75), (r.right, 75), 3)

    def button(
        self, key, rect, title="", symbol=None, kind="plain", active=False, size=16
    ):
        s, r = self.surface, pg.Rect(rect)
        hover = self.zone(key, r)
        if active:
            bg, fg, border = INK, WHITE, None
        elif kind == "primary":
            bg, fg, border = ("#B63518" if hover else ACCENT), WHITE, None
        elif kind == "outline":
            bg, fg, border = LIGHT if hover else BG, INK, MUTED if hover else "#CECEC4"
        else:
            bg, fg, border = (LIGHT if hover else None), INK, None
        if bg:
            box(s, r, bg, 6, border)
        spacing = 27 if symbol and title else 0
        if symbol:
            x = (
                r.centerx - (font(size, 750).size(title)[0] + 7) // 2
                if title
                else r.centerx
            )
            icon(s, symbol, x, r.centery, fg, 19 if title else 21)
        if title:
            label(
                s,
                title,
                r.centerx + spacing // 2,
                r.centery,
                size,
                fg,
                750,
                "center",
                r.w - spacing - 8,
            )
        return hover

    def sidebar(self, title, hint):
        s = self.surface
        label(s, title, 892, 130, 26, INK, 950)
        label(s, hint, 892, 169, 14, MUTED, 550, limit=270)
        rule(s, 203)
        rule(s, 626)

    def next(self, title):
        self.button("back", (892, 646, 48, 48), symbol="back", kind="outline")
        r = pg.Rect(952, 646, 204, 48)
        self.button("next", r, kind="primary")
        label(self.surface, title, r.x + 17, r.centery, 16, WHITE, 750)
        icon(self.surface, "right", r.right - 24, r.centery, WHITE, 20)

    def options(self, names, labels, y, current, height=42):
        s = self.surface
        box(s, (892, y, 264, height), "#EAE9E2", 6)
        width = 258 / len(names)
        for i, (key, title) in enumerate(zip(names, labels)):
            r = pg.Rect(895 + round(i * width), y + 3, round(width), height - 6)
            hot = self.zone(key, r)
            if key == current:
                box(s, r, WHITE, 4, "#D5D4CA")
            label(
                s,
                title,
                r.centerx,
                r.centery,
                14,
                INK if key == current or hot else MUTED,
                750,
                "center",
                r.w - 6,
            )

    def status(self, title, detail="", symbol="mouse", paused=False):
        s = self.surface
        icon(s, symbol, 40, 746, MUTED, 17)
        label(s, title, 58, 746, 14, MUTED)
        if detail:
            label(s, detail, 815, 746, 14, MUTED, 550, "midright")
        shortcut = "Phím cách" if self.step == 3 else "Enter"
        action = "Tạm dừng" if self.step == 3 and not paused else "Tiếp tục"
        text = label(s, action, 1156, 746, 14, MUTED, 550, "midright")
        keycap(s, shortcut, text.left - 18 - font(13, 750).size(shortcut)[0] // 2, 746)

    def _sync_cursor(self):
        if not self._system_cursors:
            return
        cursor = (
            pg.SYSTEM_CURSOR_HAND if self.hit(self.pointer) is not None else self.cursor
        )
        if cursor != self._last_cursor:
            try:
                pg.mouse.set_cursor(cursor)
                self._last_cursor = cursor
            except pg.error:
                self._system_cursors = False

    def finish(self, hints=()):
        from src.ui.project_info import draw_project_info

        s = self.surface
        self._sync_cursor()
        if self.message and pg.time.get_ticks() < self.until:
            width = min(740, font(16, 750).size(self.message)[0] + 48)
            box(s, (432 - width // 2, 652, width, 48), INK, 6, shadow=True)
            label(s, self.message, 432, 676, 16, WHITE, 750, "center", width - 20)
        if self.help:
            if "home" in self.controls:
                hints = [*hints, ("Home", "Về màn hình chọn nhân vật")]
            shade = pg.Surface((WORK_WIDTH, WORK_HEIGHT), pg.SRCALPHA)
            shade.fill((29, 30, 22, 108))
            s.blit(shade, (0, 0))
            row_height = min(46, (WORK_HEIGHT - 176) // max(1, len(hints)))
            h = 148 + len(hints) * row_height
            top = (WORK_HEIGHT - h) // 2
            box(s, (332, top, 536, h), BG, 9, LINE, shadow=True)
            icon(s, "keys", 375, top + 44, INK, 27)
            label(s, "Hướng dẫn nhanh", 402, top + 44, 23, INK, 950)
            icon(s, "close", 824, top + 44, MUTED, 22)
            for i, (key, title) in enumerate(hints):
                y = top + 97 + i * row_height
                box(s, (362, y - 17, 123, 34), LIGHT, 4, LINE)
                label(s, key, 423, y, 15, INK, 750, "center", 114)
                label(s, title, 503, y, 16, limit=338)
            label(s, "Nhấn để đóng", 600, top + h - 34, 15, MUTED, 550, "center")
        # Vẽ sau cả hộp thoại, bên ngoài sân khấu và vùng điều khiển.
        draw_project_info(s)
        r = self.viewport
        full = r.size == self.screen.get_size()
        if not full:
            self.screen.fill(BG)
        if r.size == SIZE:
            self.screen.blit(s, r)
        elif (
            full
            and self.screen.get_masks() == s.get_masks()
            and self.screen.get_bitsize() == s.get_bitsize()
        ):
            pg.transform.smoothscale(s, r.size, self.screen)
        else:
            if self._scaled is None or self._scaled.get_size() != r.size:
                self._scaled = pg.Surface(r.size, depth=s)
            pg.transform.smoothscale(s, r.size, self._scaled)
            self.screen.blit(self._scaled, r)
        pg.display.flip()

    def events(self, *, quit_on_escape=True):
        """Phát sự kiện kèm vị trí trong thiết kế và tên nút nhấn."""
        for event in pg.event.get():
            if event.type == pg.QUIT:
                raise SystemExit
            key = event.key if event.type == pg.KEYDOWN else None
            pos = self.point(event.pos) if hasattr(event, "pos") else self.pointer
            clicked = event.type == pg.MOUSEBUTTONDOWN and event.button == 1
            action = self.hit(pos) if clicked else None
            if self.help:
                # Trình sửa vẫn cần kết thúc nét cọ nếu người dùng nhả chuột
                # hoặc chuyển cửa sổ trong lúc bảng phím tắt đang mở.
                if event.type in (pg.MOUSEBUTTONUP, pg.WINDOWFOCUSLOST):
                    yield event, pos, None, None
                if key is not None or clicked:
                    self.help = False
                continue
            if key == pg.K_ESCAPE and quit_on_escape:
                raise SystemExit
            if key == pg.K_F1 or action == "help":
                self.help = True
                continue
            if action == "logo" or (key == pg.K_HOME and "home" in self.controls):
                action = "home"
            yield event, pos, action, key
