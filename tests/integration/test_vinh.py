"""Từ giao diện tới ảnh con, đầu ra PNG và va chạm trên cùng khung hình."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import cv2
import numpy as np
import pygame
import pytest

import main
from src.app import App, run_app
from src.compositing.layers import character_bbox
from src.preprocessing.foreground import character_mask
from src.preprocessing.image_input import load_image, save_image
from src.samples import REST_JOINTS, draw_character
from src.sources import MouseSource, PresetSource
from src.ui import screens
from src.ui.editor import MaskEditor
from src.ui.studio import SIZE


def test_kt02_restore_fingertip_and_move_with_arm():
    drawing = draw_character()
    cv2.line(drawing, (355, 186), (378, 186), (5, 42, 200), 4)
    mask = character_mask(drawing)
    mask[180:192, 374:382] = 0
    app = App(drawing, REST_JOINTS, mask)
    angles = {"forearm_r": -90}
    root = REST_JOINTS["hip"]
    app.step(angles, root, set())
    assert app.last_alpha[102, 292] == 0
    editor = MaskEditor(mask, 0.5, 20, 10)
    assert editor.paint(208, 103, radius=2, previous=(206, 103))
    assert mask[186, 376] == 255
    app.update_mask(mask)
    frame, _ = app.step(angles, root, set())
    assert app.last_alpha[102, 292] == 255
    assert frame[102, 292].tolist() == [5, 42, 200]
    assert app.last_alpha[186, 376] == 0


def test_restored_png_alpha_and_color_survive_rigging():
    bgr = draw_character()
    alpha = character_mask(bgr)
    alpha[186, 292] = 128
    app = App(np.dstack((bgr, alpha)), REST_JOINTS)
    frame, _ = app.step({}, REST_JOINTS["hip"], set())
    assert np.array_equal(app.last_alpha[:500, :400], alpha)
    assert np.max(np.abs(frame[186, 292].astype(int) -
                         (bgr[186, 292] * (128 / 255) + app.bg[186, 292] * (127 / 255)))) <= 1


def test_kt08_gap_and_hit_on_same_frame_then_dodge_once():
    app = App(draw_character(), REST_JOINTS)
    app.set_mode("obstacle")
    app.frame_no = 1
    game = app.game
    game.size = 4
    for x in (198, 175):
        game.spawn(x)
        game.obstacles[-1]["y"] = 395
    app.step({}, REST_JOINTS["hip"], set())
    assert app.last_box == character_bbox(app.last_alpha)
    assert not app.last_alpha[400:404, 198:202].any()
    assert game.hits == 1
    for _ in range(15):
        app.step({}, REST_JOINTS["hip"], set())
    assert (game.hits, game.score) == (1, 1)


def test_mouse_shift_leaves_previous_collision_position():
    app = App(draw_character(), REST_JOINTS)
    app.set_mode("obstacle")
    src = MouseSource(app)
    app.step(*src.get(app, 0, None, {}))
    app.game.obstacles.clear()
    left = app.last_box[0]
    for i in range(20):
        app.step(*src.get(app, i / 30, None, {"right": True}))
    assert app.last_box[0] == left + 160
    app.game.spawn(370)
    app.game.obstacles[0]["y"] = 570
    for _ in range(10):
        app.step(*src.get(app, 1, None, {}))
    assert (app.game.score, app.game.hits) == (1, 0)


def test_zoomed_editor_ignores_both_margins():
    pygame.init()
    screen = pygame.display.set_mode(SIZE)
    mask = np.zeros((500, 400), np.uint8)
    e = pygame.event.Event
    pygame.event.clear()
    for key in (pygame.K_TAB, pygame.K_MINUS, pygame.K_MINUS):
        pygame.event.post(e(pygame.KEYDOWN, key=key))
    # 50 %, lề màn hình (324, 275), lề ảnh nguồn 50 px ở trên.
    for point in ((323, 368), (424, 285), (501, 368)):
        pygame.event.post(e(pygame.MOUSEBUTTONDOWN, pos=point, button=1))
        pygame.event.post(e(pygame.MOUSEBUTTONUP, pos=point, button=1))
    pygame.event.post(e(pygame.KEYDOWN, key=pygame.K_RETURN))
    out = screens.run_mask_screen(screen, draw_character(), mask, (0, 50, 400, 400))
    assert out[186, 354] == 255 and not out[:50].any() and not out[:, :10].any()


@pytest.mark.parametrize("key", [pygame.K_o, pygame.K_p, None])
def test_input_screen_opens_file_or_accepts_drop(tmp_path, monkeypatch, key):
    pygame.init()
    screen = pygame.display.set_mode(SIZE)
    path = tmp_path / "hình mẫu.png"
    save_image(path, draw_character())
    monkeypatch.setattr(screens, "_select_path", lambda: str(path))
    pygame.event.clear()
    event = (pygame.event.Event(pygame.KEYDOWN, key=key) if key is not None else
             pygame.event.Event(pygame.DROPFILE, file=str(path)))
    pygame.event.post(event)
    image, photo = screens.run_input_screen(screen)
    assert np.array_equal(image, draw_character())
    assert photo == (key == pygame.K_p)


def test_cancel_picker_keeps_drawing(monkeypatch):
    pygame.init()
    screen = pygame.display.set_mode(SIZE)
    monkeypatch.setattr(screens, "_select_path", lambda: "")
    pygame.event.clear()
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(269, 215)))
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_o))
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert screens.run_drawing_screen(screen)[65, 45].max() < 60


def test_game_loop_switches_modes_and_only_opens_camera_on_request(monkeypatch):
    app = App(draw_character(), REST_JOINTS)
    seen, opened = [], []
    e = pygame.event.Event
    events = iter([[], [e(pygame.KEYDOWN, key=pygame.K_2)],
                   [e(pygame.KEYDOWN, key=pygame.K_3), e(pygame.KEYDOWN, key=pygame.K_TAB)],
                   [e(pygame.KEYDOWN, key=pygame.K_TAB)], [e(pygame.QUIT)]])
    monkeypatch.setattr(pygame.event, "get", lambda: next(events))
    from src.ui import display
    show = display.show

    def check(screen, frame, text):
        show(screen, frame, text)
        seen.append((app.mode, text))

    def missing():
        opened.append(app.mode)
        raise FileNotFoundError("thử thiếu mô hình")

    monkeypatch.setattr(display, "show", check)
    run_app(app, {"mouse": MouseSource(app), "preset": PresetSource(app)}, webcam_factory=missing)
    assert [m for m, _ in seen] == ["preview", "whack", "obstacle", "obstacle"]
    assert "Điểm" in seen[1][1] and "động tác mẫu" in seen[2][1]
    assert "Va chạm" in seen[3][1] and "chuột" in seen[3][1]
    assert opened == ["obstacle"]


def test_interactive_mode_respects_flag(monkeypatch):
    seen = []
    monkeypatch.setattr(main, "run_app", lambda app, *a, **kw: seen.append(app.mode))
    main.main(["--sample", "--mode", "obstacle"])
    assert seen == ["obstacle"]


def test_auto_export_uses_paths_outside_launch_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    main.main(["--sample", "--auto", "2", "--export", "dữ liệu", "--save", "ảnh"])
    assert load_image("dữ liệu/character_rgba.png").shape == (500, 400, 4)
    assert load_image("ảnh/whack_0000.png").shape == (600, 800, 3)


@pytest.mark.parametrize("arg", ["0", "-1"])
def test_auto_invalid_count_exits_with_usage(arg):
    with pytest.raises(SystemExit) as err:
        main.main(["--sample", "--auto", arg])
    assert err.value.code == 2
