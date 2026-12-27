"""Bảng chọn hình nhìn nghiêng trong chế độ Xem thử."""

from time import monotonic

import cv2
import pygame as pg

from src.character.view_generation import ViewJob, load_views
from src.rendering.views import ANGLES
from src.ui.studio import ACCENT, BG, INK, LIGHT, LINE, MUTED, WHITE, box, label

DIALOG = pg.Rect(65, 162, 718, 470)
TITLES = ("Trái", "Chếch trái", "Chính diện", "Chếch phải", "Phải")


class ViewPicker:
    def __init__(self, app):
        self.app = app
        self.open = self.attempted = False
        self.job = None
        self.thumbnails = {}
        if not app.original_views:
            cached = load_views(app.front_head)
            if cached:
                app.install_views(cached)

    def close(self):
        if self.job:
            self.job.close()
            self.job = None

    def poll(self, ui):
        if self.job and self.job.future.done():
            try:
                result = self.job.future.result()
                if result is None:
                    ui.notify("Đã hủy tạo góc nhìn. Nhân vật vẫn được giữ nguyên.")
                    return
                self.app.install_views(result)
                self.thumbnails.clear()
                if self.app.drawn_views and self.app.keep_ink:
                    ui.notify("Đã tạo xong. Nhấn G và chọn Ảnh đã tạo để so sánh với hình vẽ.")
                    return
                ui.notify(
                    "Đã tạo xong. Nhấn G để chọn hướng nhìn."
                    if not self.open
                    else "Đã cập nhật góc nhìn."
                )
            except (OSError, RuntimeError, ValueError, cv2.error) as error:
                ui.notify(str(error))
            finally:
                self.close()

    def handle(self, ui, event, pos, action, key):
        app = self.app
        if app.mode != "preview":
            return False
        if action == "views" or key == pg.K_g:
            self.open = not self.open
        elif key in (pg.K_q, pg.K_e, pg.K_0):
            if not app.views and key != pg.K_0:
                self.open = True
                return True
            index = ANGLES.index(app.facing) + (1 if key == pg.K_e else -1)
            angle = 0 if key == pg.K_0 else ANGLES[max(0, min(index, len(ANGLES) - 1))]
            app.follow_views = False
            app.set_view(angle, app.whole_body)
        elif not self.open:
            return False
        elif (
            key == pg.K_ESCAPE
            or action == "close_views"
            or (event.type == pg.MOUSEBUTTONDOWN and not DIALOG.collidepoint(pos))
        ):
            self.open = False
        elif action == "generate" and not self.job:
            try:
                self.job = ViewJob(
                    app.front_head,
                    retry=self.attempted or bool(app.original_views),
                    angle=app.facing if app.original_views else 0,
                )
                self.attempted = True
            except (ValueError, OSError) as error:
                ui.notify(str(error))
        elif action == "cancel_views" and self.job:
            self.job.close()
        elif action in ("whole", "head"):
            app.set_view(app.facing, action == "whole")
        elif action == "follow":
            app.follow_views = not app.follow_views
        elif action == "ink" and app.original_views:
            app.keep_ink = not app.keep_ink
            app.install_views(app.original_views)
            self.thumbnails.clear()
        elif isinstance(action, str) and action.startswith("angle_"):
            app.follow_views = False
            app.set_view(int(action[6:]), app.whole_body)
            self.open = False
        return True

    def _portrait(self, surface, angle, rect):
        if angle not in self.thumbnails:
            img = self.app.views[angle] if angle else self.app.front_head
            if img is None:
                return
            h, w = img.shape[:2]
            src = pg.image.frombuffer(img.tobytes(), (w, h), "BGRA")
            self.thumbnails[angle] = pg.transform.smoothscale(
                src, src.get_rect().fit(rect).size
            )
        art = self.thumbnails[angle]
        surface.blit(art, art.get_rect(center=rect.center))

    def draw(self, ui):
        app, s = self.app, ui.surface
        ui.controls.clear()
        box(s, s.get_rect(), "#151B1678", 0)
        box(s, DIALOG, BG, 12, shadow=True)
        label(s, "Góc nhìn 2D", 93, 207, 25, INK, 950)
        ui.button("close_views", (717, 185, 42, 42), symbol="close")
        if app.views:
            label(
                s,
                "Chọn một hình để áp dụng. Dùng Q và E để đổi hướng, phím 0 để nhìn thẳng.",
                93,
                252,
                15,
                MUTED,
                limit=656,
            )
            for i, (angle, title) in enumerate(zip(ANGLES, TITLES)):
                r = pg.Rect(93 + 134 * i, 280, 125, 146)
                hot = ui.zone(f"angle_{angle}", r)
                active = angle == app.facing
                box(
                    s,
                    r,
                    "#FAE9DF" if active else LIGHT if hot else WHITE,
                    9,
                    ACCENT if active else LINE,
                )
                self._portrait(s, angle, pg.Rect(r.x + 9, r.y + 10, 107, 95))
                if angle in app.protected_views:
                    title += " *"
                label(
                    s,
                    title,
                    r.centerx,
                    r.bottom - 22,
                    14,
                    ACCENT if active else INK,
                    750,
                    "center",
                )
            ui.button(
                "whole",
                (93, 450, 121, 40),
                "Cả người",
                kind="outline",
                active=app.whole_body,
            )
            ui.button(
                "head",
                (222, 450, 111, 40),
                "Chỉ đầu",
                kind="outline",
                active=not app.whole_body,
            )
            ui.button(
                "follow",
                (493, 450, 261, 40),
                ("✓  " if app.follow_views else "") + "Theo webcam hoặc video",
                kind="outline",
                active=app.follow_views,
                size=15,
            )
            if app.drawn_views and app.original_views:
                ui.button(
                    "ink", (341, 450, 144, 40), "Ảnh đã tạo" if app.keep_ink else "Hình vẽ",
                    kind="outline", size=15,
                )
            elif app.protected_views or not app.keep_ink:
                ui.button(
                    "ink", (341, 450, 144, 40), "Giữ nét gốc",
                    kind="outline", active=app.keep_ink, size=15,
                )
            hint = (
                "Chọn Webcam hoặc Mở video trên sân khấu."
                if app.follow_views
                else "Ảnh gốc luôn được giữ ở chính giữa."
            )
            if app.drawn_views:
                hint = "Mochi đang dùng bốn góc vẽ sẵn." if app.keep_ink else "Mochi đang dùng các góc vừa tạo."
            elif app.protected_views:
                hint = "* Ảnh tạo ra bị lệch màu. Tắt Giữ nét gốc để xem ảnh đã tạo."
            label(s, hint, 93, 518, 14, MUTED)
        else:
            box(s, (93, 253, 205, 213), WHITE, 10, LINE)
            self._portrait(s, 0, pg.Rect(108, 267, 175, 155))
            label(s, "Đầu nhân vật", 195, 442, 14, MUTED, 750, "center")
            label(s, "Quay mặt sang trái và phải", 325, 278, 20, INK, 950)
            for row, line in enumerate(
                (
                    "Tạo bốn góc nhìn từ phần đầu đã tách.",
                    "Bạn có thể quay riêng đầu hoặc cả người.",
                    "Nếu ảnh bên trái bị cắt sai, hãy sửa khớp",
                    "và mặt nạ trước khi tạo.",
                )
            ):
                label(s, line, 325, 324 + 31 * row, 16, MUTED)
            label(
                s,
                "Xử lý ngay trên máy. Bạn có thể đóng bảng này trong lúc chờ.",
                93,
                506,
                15,
                MUTED,
            )
        if self.job:
            p = self.job.progress
            elapsed = int(monotonic() - self.job.started)
            phase = f"Đang tạo góc nhìn · {p}%" if p else self.job.phase
            label(
                s,
                f"{phase} · {elapsed} giây",
                93,
                553,
                15,
                INK,
                750,
            )
            box(s, (93, 576, 460, 7), LINE, 3)
            if p:
                box(s, (93, 576, round(p * 4.6), 7), ACCENT, 3)
            if self.job.cancelled.is_set():
                label(s, "Đang hủy…", 680, 570, 15, MUTED, 750, "center")
            else:
                ui.button("cancel_views", (599, 548, 155, 44), "Hủy", kind="outline")
        else:
            button = "Tạo lại góc này" if app.facing else "Tạo lại bốn góc"
            ui.button(
                "generate",
                (542, 548, 212, 46),
                button if app.original_views else "Tạo góc nhìn",
                kind="outline" if app.views else "primary",
            )
            if app.original_views:
                hint = (
                    "Ba góc còn lại được giữ nguyên."
                    if app.facing
                    else "Dùng Q hoặc E để chọn riêng góc cần tạo lại."
                )
                label(s, hint, 93, 571, 14, MUTED)
