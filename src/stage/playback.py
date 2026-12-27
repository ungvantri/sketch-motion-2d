"""Trình phát chuyển động và trò chơi, cùng hệ tọa độ với cảnh OpenCV."""

from pathlib import Path

import cv2
import pygame as pg

from src.motion.mouse import MouseSource
from src.motion.video import VIDEO_EXTENSIONS, VideoSource
from src.stage.background_picker import BackgroundPicker
from src.stage.game_audio import GameAudio
from src.stage.motion_picker import (
    MOTION_DIALOG,
    change_speed,
    draw_motion_list,
    motion_controls,
)
from src.stage.recording import Recorder
from src.stage.scoreboard import results, scoreboard
from src.stage.session import MODES
from src.stage.video_controls import draw_record_button, open_videos, toggle_recording
from src.stage.view_picker import ViewPicker
from src.stage.webcam_preview import draw_preview
from src.ui import display
from src.ui.file_dialog import select_path
from src.ui.studio import (
    BG,
    INK,
    LIGHT,
    STAGE,
    WHITE,
    Studio,
    box,
    icon,
    keycap,
    label,
    rule,
    window,
)


def _panel(ui, app, current, names, paused, picker, recorder, audio, source, can_save=False):
    s = ui.surface
    camera = current in ("webcam", "video")
    if camera:
        draw_preview(
            s, getattr(source, "preview", None), getattr(source, "preview_points", {}),
            paused, clip=source if current == "video" else None,
        )
        rule(s, 626)
    elif current == "preset":
        motion_controls(ui, source)
    elif app.mode == "whack":
        ui.sidebar("Đập chuột", "45 giây  ·  Chuột vàng ×3 điểm")
    elif app.mode == "obstacle":
        ui.sidebar("Né vật cản", f"Cấp {app.game.level}  ·  Nhặt khiên để đỡ một đòn")
    else:
        ui.sidebar("Sân khấu", "Kéo từng tay, thả để giữ tư thế.")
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
    ui.button(
        "open_video", (1029, 407, 127, 32),
        "Đổi video" if current == "video" else "Mở video",
        "movie", "outline", current == "video", 14,
    )
    labels = {"mouse": "Chuột", "preset": "Mẫu", "webcam": "Webcam"}
    ui.options(names, [labels[key] for key in names], 445, current, 40)
    hint = {
        "mouse": "Kéo cổ tay để tạo dáng. Nhấp phải để về dáng gốc.",
        "preset": "M để chọn động tác, phím [ và ] để chuyển bài",
        "webcam": "Đứng lùi để webcam thấy cả hai tay và chân.",
        "video": "O để đổi video  ·  Phát lại khi hết clip",
    }[current]
    if app.mode == "obstacle" and current == "mouse":
        hint = "Dùng phím mũi tên trái, phải"
    if app.mode == "whack" and current == "mouse":
        hint = "Di chuột để chạm mục tiêu trước khi vòng màu biến mất"
    ui.status(hint, "", "mouse" if current == "mouse" else "movie", paused)
    if app.game and audio.device:
        ui.button(
            "audio",
            (486, 729, 104, 34),
            "Âm thanh" if audio.enabled else "Tắt tiếng",
            kind="outline",
            active=audio.enabled,
            size=13,
        )
    draw_record_button(ui, recorder)
    if app.mode == "preview":
        ui.button("views", (840, 729, 145, 34), "Góc nhìn  ·  G", kind="outline", size=14)
    picker.draw(ui, app.scene)
    if can_save:
        ui.button("edit", (892, 642, 90, 54), "Sửa khớp", kind="outline", size=15)
        ui.button("save", (990, 642, 58, 54), "Lưu", kind="outline", size=15)
    else:
        ui.button("edit", (892, 642, 154, 54), "Sửa khớp", "rig", "outline", size=16)
    ui.button("restart", (1056, 642, 46, 54), symbol="restart", kind="outline")
    ui.button("pause", (1110, 642, 46, 54), symbol="play" if paused else "pause", kind="primary")


def _can_leave(recorder, ui):
    """Nếu không lưu được video, giữ sân khấu để người dùng thấy thông báo."""
    if recorder.active:
        try:
            recorder.stop()
        except OSError as error:
            ui.notify(f"Không lưu được MP4. {error}")
            return False
    return True


def _open_video(ui, app, fps, path=None):
    try:
        path = path or select_path(video=True, title="Chọn video chuyển động")
        if path:
            return VideoSource(app, path, fps)
    except ImportError as error:
        if path:
            ui.notify("Thiếu MediaPipe. Chạy python -m pip install -r requirements.txt")
        else:
            ui.notify("Hãy kéo tệp video vào sân khấu.")
        print(error)
    except (OSError, RuntimeError, ValueError, cv2.error) as error:
        print(error)
        if isinstance(error, FileNotFoundError):
            ui.notify("Thiếu mô hình tư thế. Chạy python -m tools.download_models")
        elif isinstance(error, ValueError):
            ui.notify(str(error))
        else:
            ui.notify("Không mở được video. Hãy thử kéo tệp MP4 khác vào sân khấu.")
    return None


def _drag_hand(source, app, event, pos):
    if event.type in (pg.MOUSEBUTTONUP, pg.WINDOWFOCUSLOST, pg.WINDOWLEAVE):
        source.end_drag()
    elif STAGE.collidepoint(pos):
        point = pos[0] - STAGE.x, pos[1] - STAGE.y
        if event.type == pg.MOUSEBUTTONDOWN:
            if event.button == 1:
                source.begin_drag(app, point)
            elif event.button == 3:
                source.reset_pose()
        elif event.type == pg.MOUSEMOTION and event.buttons[0]:
            source.move_drag(app, point)


def _play(app, sources, first, fps, webcam_factory, save, backgrounds, recorder, views):
    pg.init()
    screen = pg.display.get_surface()
    if screen is None:
        screen = window()
    ui = Studio(screen)
    picker = BackgroundPicker(app.scene, backgrounds)
    audio = GameAudio()
    stage = pg.Surface(STAGE.size)
    names = list(sources)
    current = first if first in names else names[0]
    if first == "video" and app.motion_video:
        clip = _open_video(ui, app, fps, app.motion_video)
        if clip:
            sources["video"] = clip
            current = "video"
    clock, t = pg.time.Clock(), 0.0
    paused, frame = False, None
    last_bg = last_parts = None
    last_ai = False
    load_body = True
    choosing = False
    preset = sources.get("preset")
    waiting = False
    controller = sources.get("mouse")
    if not isinstance(controller, MouseSource):
        controller = None
    help_rows = [
        ("1 / 2 / 3", "Chọn chế độ hoặc chơi lại"),
        ("Tab", "Đổi nguồn điều khiển"),
        ("Xem thử", "Kéo cổ tay, nhấp phải để về dáng gốc"),
        ("G  /  Q E  /  0", "Góc nhìn, xoay trái phải, nhìn thẳng"),
        ("M  /  [  ]", "Chọn bài hoặc chuyển động tác"),
        ("O / Kéo thả", "Cho nhân vật làm theo video"),
        ("R", "Quay hoặc dừng và lưu MP4"),
        ("S", "Bật hoặc tắt âm thanh trò chơi"),
        ("Enter", "Chơi lại khi kết thúc"),
        ("B / Kéo thả", "Thêm ảnh làm phông nền"),
        ("Trái / Phải", "Dịch nhân vật khi dùng chuột"),
        ("Space", "Tạm dừng hoặc tiếp tục"),
        ("Backspace", "Chỉnh lại khớp"),
        ("Esc", "Thoát ứng dụng"),
    ]
    ui.start(3, True)
    if save:
        help_rows.append(("Ctrl + S", "Lưu nhân vật và phông nền"))
    _panel(ui, app, current, names, paused, picker, recorder, audio, sources[current], bool(save))
    while True:
        views.poll(ui)
        try:
            for e, pos, action, key in ui.events(quit_on_escape=False):
                if not choosing and views.handle(ui, e, pos, action, key):
                    continue
                if controller and current == "mouse" and app.mode == "preview" and not (
                    paused or choosing or ui.help
                ):
                    _drag_hand(controller, app, e, pos)
                if action in ("home", "pause_home") or key == pg.K_HOME:
                    if _can_leave(recorder, ui):
                        return "home"
                    choosing = False
                    continue
                if choosing:
                    outside = e.type == pg.MOUSEBUTTONDOWN and not MOTION_DIALOG.collidepoint(pos)
                    if action == "close_motions" or key in (pg.K_m, pg.K_ESCAPE) or outside:
                        choosing = False
                    elif isinstance(action, str) and action.startswith("pick_"):
                        preset.select(action[5:], transition_from=app)
                        current, t, choosing, paused = "preset", 0.0, False, False
                    continue
                if key == pg.K_ESCAPE:
                    raise SystemExit
                dropped = e.type == pg.DROPFILE and Path(e.file).suffix.lower() in VIDEO_EXTENSIONS
                if action == "open_video" or key == pg.K_o or dropped:
                    clip = _open_video(ui, app, fps, e.file if dropped else None)
                    if clip:
                        if "video" in sources:
                            sources["video"].close()
                        sources["video"] = clip
                        app.motion_video = clip.path
                        current, t, paused = "video", 0.0, False
                        if app.game and app.game.finished:
                            app.set_mode(app.mode)
                    continue
                if action == "record" or key == pg.K_r:
                    toggle_recording(recorder, ui)
                    if recorder.active:
                        paused = False
                        if app.game and app.game.finished:
                            app.set_mode(app.mode)
                            t = 0.0
                    continue
                if action == "videos":
                    open_videos(ui)
                    continue
                if action == "audio" or (key == pg.K_s and not getattr(e, "mod", 0) & pg.KMOD_CTRL):
                    if audio.device:
                        audio.enabled = not audio.enabled
                    continue
                if preset and (action in ("motions", "preset") or key == pg.K_m):
                    choosing = True
                    continue
                if preset and (
                    action in ("previous_motion", "next_motion")
                    or key in (pg.K_LEFTBRACKET, pg.K_RIGHTBRACKET)
                ):
                    choices = list(preset.choices)
                    step = -1 if action == "previous_motion" or key == pg.K_LEFTBRACKET else 1
                    preset.select(
                        choices[(choices.index(preset.selected) + step) % len(choices)], transition_from=app
                    )
                    current, t, paused = "preset", 0.0, False
                    continue
                if action == "speed":
                    t = change_speed(preset, t)
                    continue
                if save and (action == "save" or (key == pg.K_s and getattr(e, "mod", 0) & pg.KMOD_CTRL)):
                    try:
                        path = save(app.scene)
                        ui.notify(f"Đã lưu trong outputs/characters/{path.name}")
                    except (OSError, ValueError, cv2.error) as err:
                        ui.notify(f"Không thể lưu nhân vật. {err}")
                    continue
                if action == "edit" or key == pg.K_BACKSPACE:
                    if not _can_leave(recorder, ui):
                        continue
                    app.source = current
                    return "edit"
                if action == "to_preview":
                    action = "preview"
                if (
                    app.game
                    and app.game.finished
                    and (action in ("again", "pause") or key in (pg.K_RETURN, pg.K_SPACE))
                ):
                    action = "restart"
                if key in (pg.K_1, pg.K_2, pg.K_3):
                    action = MODES[key - pg.K_1]
                elif key == pg.K_TAB:
                    action = names[0] if current == "video" else names[(names.index(current) + 1) % len(names)]
                if action in MODES or action == "restart":
                    app.set_mode(app.mode if action == "restart" else action)
                    if controller:
                        controller.reset_pose()
                    if preset:
                        preset.select(preset.selected)
                    t, paused = 0.0, False
                elif action in names:
                    current, paused = action, False
                    if current == "preset":
                        preset.select(preset.selected, transition_from=app)
                        t = 0
                elif key == pg.K_SPACE or action in ("pause", "pause_stage", "resume"):
                    paused = not paused
                else:
                    scene = picker.choose(ui, e, action, key)
                    if scene is not None:
                        app.set_scene(scene)
        except SystemExit:
            if _can_leave(recorder, ui):
                return None
            choosing = False
        # Hai tác vụ dùng chung GPU. Nạp lại một lần khi tạo góc xong hoặc bị hủy.
        if views.job is not None:
            if app.body is not None:
                app.close_body()
            load_body = True
        elif load_body:
            load_body = False
            if not app.start_body():
                ui.notify("Thiếu bộ làm mượt. Đang dùng ghép lớp 2D.")
        active_ai = app.body is not None and app.body.ready()
        if app.body is not None and app.body.failed:
            app.close_body()
            ui.notify("Không chạy được bộ làm mượt. Đang dùng ghép lớp 2D.")
        loading = app.body is not None and not active_ai
        if current != "video" and "video" in sources:
            sources.pop("video").close()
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
        modal = choosing or views.open or views.job is not None or loading
        if controller and (current != "mouse" or paused or ui.help or modal):
            controller.end_drag()
        mouse = None
        if not modal and not paused and not ui.help and STAGE.collidepoint(ui.pointer):
            mouse = (ui.pointer[0] - STAGE.x, ui.pointer[1] - STAGE.y)
        finished = app.game and app.game.finished
        if frame is None and modal:
            # Trong lúc nạp, giữ dáng gốc và không tiêu thụ khung video hay thời gian chơi.
            pose = ({}, app.root0, {})
            hips_visible = hands_visible = True
            frame, text = app.step(*pose, advance=False)
        elif frame is None or not (paused or ui.help or modal or finished):
            pressed = pg.key.get_pressed()
            keys = {"left": pressed[pg.K_LEFT], "right": pressed[pg.K_RIGHT]}
            try:
                pose = src.get(app, t, mouse, keys)
            except (RuntimeError, OSError, ValueError, cv2.error):
                if current not in ("webcam", "video") or "mouse" not in sources:
                    raise
                src.close()
                if current == "video":
                    sources.pop("video")
                    ui.notify("Video bị gián đoạn. Đã chuyển sang chuột.")
                else:
                    sources["webcam"] = None
                    ui.notify("Mất kết nối webcam. Đã chuyển sang chuột. Bạn có thể mở lại webcam.")
                current = "mouse"
                src = sources[current]
                pose = src.get(app, t, mouse, keys)
            hips_visible = getattr(src, "hips_visible", True)
            hands_visible = current not in ("webcam", "video") or bool(pose[2])
            waiting = (app.mode == "obstacle" and not hips_visible) or (
                app.mode == "whack" and not hands_visible
            )
            frame, text = app.step(*pose, hips_visible=hips_visible, hands_visible=hands_visible)
            if app.game and not waiting:
                audio.update(app)
            t += 1 / fps
            if recorder.active and not (paused or ui.help or modal):
                try:
                    recorder.write(frame)
                except (OSError, ValueError) as error:
                    ui.notify(str(error))
            finished = app.game and app.game.finished
            if finished and recorder.active:
                toggle_recording(recorder, ui)
        elif last_bg is not app.bg or last_parts is not app.parts or last_ai != active_ai:
            # Đổi nền hoặc góc nhìn lúc dừng chỉ vẽ lại tư thế đang xem.
            # Không đọc khung video kế tiếp, chạy đồng hồ hay ghi thêm MP4.
            frame, text = app.step(
                *pose, hips_visible=hips_visible, hands_visible=hands_visible, advance=False
            )
        last_bg, last_parts, last_ai = app.bg, app.parts, active_ai
        if (
            controller and src is controller and app.mode == "preview" and mouse is not None
            and (controller.drag or controller.wrist_at(app, app.joints, mouse))
        ):
            ui.cursor = pg.SYSTEM_CURSOR_HAND
        display.show(stage, frame, f"{text}\n{src.name}")
        if app.game:
            scoreboard(stage, app, waiting)
        if paused or finished:
            overlay = pg.Surface(stage.get_size(), pg.SRCALPHA)
            overlay.fill((22, 27, 21, 120))
            stage.blit(overlay, (0, 0))
        ui.surface.blit(stage, STAGE)
        if finished:
            results(ui, app)
        elif paused:
            cx, cy = STAGE.center
            box(ui.surface, (cx - 168, cy - 72, 336, 144), BG, 9, shadow=True)
            label(ui.surface, "Đã tạm dừng", cx, cy - 33, 22, INK, 950, "center")
            ui.button("pause_home", (cx - 144, cy + 4, 138, 44), "Trang chủ", "home", "outline")
            ui.button("resume", (cx + 6, cy + 4, 138, 44), "Tiếp tục", "play", "primary")
            # Đăng ký nền sau hai nút để thao tác trên nút được ưu tiên.
            ui.zone("pause_stage", STAGE)
        _panel(ui, app, current, names, paused or finished, picker, recorder, audio, src, bool(save))
        if loading:
            box(ui.surface, (285, 642, 278, 40), INK, 6)
            label(ui.surface, "Đang nạp bộ làm mượt…", 424, 662, 16, WHITE, 750, "center")
        if choosing:
            draw_motion_list(ui, app, preset)
        elif views.open:
            views.draw(ui)
        ui.finish(help_rows)
        clock.tick(fps)


def run_app(app, sources, first="mouse", fps=30, webcam_factory=None, save=None, backgrounds=None):
    """Chỉ mở webcam khi được chọn và luôn trả thiết bị khi rời chế độ đó."""
    sources = dict(sources)
    if webcam_factory is not None:
        sources["webcam"] = None
    recorder = Recorder((app.W, app.H), fps)
    views = ViewPicker(app)
    try:
        return _play(
            app,
            sources,
            first,
            fps,
            webcam_factory,
            save,
            [] if backgrounds is None else backgrounds,
            recorder,
            views,
        )
    finally:
        try:
            app.close_body()
            views.close()
            if sources.get("video") is not None:
                sources["video"].close()
            if sources.get("webcam") is not None:
                sources["webcam"].close()
        finally:
            if recorder.active:
                recorder.stop()
