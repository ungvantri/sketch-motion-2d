"""Trình phát chuyển động và trò chơi, cùng hệ tọa độ với cảnh OpenCV."""

import cv2
import pygame as pg

from src.stage.background_picker import BackgroundPicker
from src.stage.session import MODES
from src.stage.webcam_preview import draw_preview
from src.ui import display
from src.ui.studio import (
    BG,
    INK,
    LIGHT,
    STAGE,
    Studio,
    box,
    icon,
    keycap,
    label,
    rule,
    window,
)


def _panel(ui, app, current, names, paused, picker, source=None, can_save=False):
    s = ui.surface
    camera = current == "webcam"
    if camera:
        draw_preview(s, getattr(source, "preview", None), getattr(source, "preview_points", {}), paused)
        rule(s, 626)
    else:
        ui.sidebar("Sân khấu", "Chọn chế độ xem hoặc trò chơi.")
    for i, (name, title, symbol) in enumerate(
        zip(MODES, ("Xem thử", "Đập chuột", "Né vật cản"), ("play", "target", "box"))
    ):
        y, height = (299 + 35 * i, 34) if camera else (235 + 49 * i, 44)
        row = pg.Rect(892, y, 264, height)
        active = app.mode == name
        hot = ui.zone(name, row)
        fg = "#A9351D" if active else INK
        if active or hot:
            box(s, row, "#F8E4DA" if active else LIGHT, 5)
        icon(s, symbol, 914, row.centery, fg, 20)
        label(s, title, 937, row.centery, 16 if camera else 17, fg, 750)
        keycap(s, str(i + 1), 1131, row.centery)
    label(s, "Điều khiển", 892, 423, 16, INK, 750)
    labels = {"mouse": "Chuột", "preset": "Mẫu", "webcam": "Webcam"}
    ui.options(names, [labels[key] for key in names], 445, current, 40)
    hint = {
        "mouse": "Di chuột để điều khiển tay",
        "preset": "Đang phát động tác mẫu",
        "webcam": "Đứng lùi để webcam thấy cả hai tay và chân.",
    }[current]
    if app.mode == "obstacle" and current == "mouse":
        hint = "Dùng phím mũi tên trái, phải"
    ui.status(hint, "800 × 600 px", "mouse" if current == "mouse" else "movie", paused)
    picker.draw(ui, app.scene)
    if can_save:
        ui.button("edit", (892, 642, 90, 54), "Sửa khớp", kind="outline", size=15)
        ui.button("save", (990, 642, 58, 54), "Lưu", kind="outline", size=15)
    else:
        ui.button("edit", (892, 642, 154, 54), "Sửa khớp", "rig", "outline", size=16)
    ui.button("restart", (1056, 642, 46, 54), symbol="restart", kind="outline")
    ui.button("pause", (1110, 642, 46, 54), symbol="play" if paused else "pause", kind="primary")


def _play(app, sources, first, fps, webcam_factory, save, backgrounds):
    pg.init()
    screen = pg.display.get_surface()
    if screen is None:
        screen = window()
    ui = Studio(screen)
    picker = BackgroundPicker(app.scene, backgrounds)
    stage = pg.Surface(STAGE.size)
    names = list(sources)
    current = first if first in names else names[0]
    clock, t = pg.time.Clock(), 0.0
    paused, frame = False, None
    mouse = None
    help_rows = [
        ("1 / 2 / 3", "Chọn chế độ hoặc chơi lại"),
        ("Tab", "Đổi nguồn điều khiển"),
        ("B / Kéo thả", "Thêm ảnh làm phông nền"),
        ("Trái / Phải", "Dịch nhân vật khi dùng chuột"),
        ("Space", "Tạm dừng hoặc tiếp tục"),
        ("Backspace", "Chỉnh lại khớp"),
        ("Esc", "Thoát ứng dụng"),
    ]
    ui.start(3, True)
    if save:
        help_rows.append(("Ctrl + S", "Lưu nhân vật và phông nền"))
    _panel(ui, app, current, names, paused, picker, can_save=bool(save))
    while True:
        try:
            for e, pos, action, key in ui.events():
                if save and (action == "save" or (key == pg.K_s and getattr(e, "mod", 0) & pg.KMOD_CTRL)):
                    try:
                        path = save(app.scene)
                        ui.notify(f"Đã lưu trong outputs/characters/{path.name}")
                    except (OSError, ValueError, cv2.error) as err:
                        ui.notify(f"Không thể lưu nhân vật. {err}")
                    continue
                if action in ("home", "pause_home"):
                    return "home"
                if action == "edit" or key == pg.K_BACKSPACE:
                    app.source = current
                    return "edit"
                if key in (pg.K_1, pg.K_2, pg.K_3):
                    action = MODES[key - pg.K_1]
                elif key == pg.K_TAB:
                    action = names[(names.index(current) + 1) % len(names)]
                if action in MODES or action == "restart":
                    app.set_mode(app.mode if action == "restart" else action)
                    t, paused = 0.0, False
                elif action in names:
                    current, paused = action, False
                elif key == pg.K_SPACE or action in ("pause", "pause_stage", "resume"):
                    paused = not paused
                else:
                    scene = picker.choose(ui, e, action, key)
                    if scene is not None:
                        app.set_scene(scene)
                        paused = False
        except SystemExit:
            return None
        if webcam_factory and current != "webcam" and sources.get("webcam") is not None:
            sources["webcam"].close()
            sources["webcam"] = None
        if current == "webcam" and sources[current] is None:
            try:
                sources[current] = webcam_factory()
            except (ImportError, RuntimeError, OSError, ValueError, cv2.error) as err:
                print("Webcam chưa dùng được, chuyển sang chuột.", err)
                if isinstance(err, (FileNotFoundError, ValueError)):
                    ui.notify("Kiểm tra mô hình webcam. Chạy python -m tools.download_models")
                elif isinstance(err, ImportError):
                    ui.notify("Thiếu MediaPipe. Chạy python -m pip install -r requirements.txt")
                else:
                    ui.notify("Không mở được webcam. Đã chuyển sang chuột.")
                current = "mouse"
        ui.start(3, True)
        src = sources[current]
        if STAGE.collidepoint(ui.pointer):
            mouse = (ui.pointer[0] - STAGE.x, ui.pointer[1] - STAGE.y)
        if frame is None or (not paused and not ui.help):
            pressed = pg.key.get_pressed()
            keys = {"left": pressed[pg.K_LEFT], "right": pressed[pg.K_RIGHT]}
            try:
                pose = src.get(app, t, mouse, keys)
            except (RuntimeError, OSError, ValueError, cv2.error):
                if current != "webcam" or "mouse" not in sources:
                    raise
                src.close()
                sources["webcam"] = None
                current = "mouse"
                src = sources[current]
                ui.notify("Mất kết nối webcam. Đã chuyển sang chuột. Bạn có thể mở lại webcam.")
                pose = src.get(app, t, mouse, keys)
            frame, text = app.step(*pose, hips_visible=getattr(src, "hips_visible", True))
            t += 1 / fps
        display.show(stage, frame, f"{text}\n{src.name}")
        if paused:
            overlay = pg.Surface(stage.get_size(), pg.SRCALPHA)
            overlay.fill((22, 27, 21, 120))
            stage.blit(overlay, (0, 0))
        ui.surface.blit(stage, STAGE)
        if paused:
            cx, cy = STAGE.center
            box(ui.surface, (cx - 168, cy - 72, 336, 144), BG, 9, shadow=True)
            label(ui.surface, "Đã tạm dừng", cx, cy - 33, 22, INK, 950, "center")
            ui.button("pause_home", (cx - 144, cy + 4, 138, 44), "Trang chủ", "home", "outline")
            ui.button("resume", (cx + 6, cy + 4, 138, 44), "Tiếp tục", "play", "primary")
            # Đăng ký nền sau hai nút để thao tác trên nút được ưu tiên.
            ui.zone("pause_stage", STAGE)
        _panel(ui, app, current, names, paused, picker, src, can_save=bool(save))
        ui.finish(help_rows)
        clock.tick(fps)


def run_app(app, sources, first="mouse", fps=30, webcam_factory=None, save=None, backgrounds=None):
    """Chỉ mở webcam khi được chọn và luôn trả thiết bị khi rời chế độ đó."""
    sources = dict(sources)
    if webcam_factory is not None:
        sources["webcam"] = None
    try:
        return _play(app, sources, first, fps, webcam_factory, save, [] if backgrounds is None else backgrounds)
    finally:
        if sources.get("webcam") is not None:
            sources["webcam"].close()
