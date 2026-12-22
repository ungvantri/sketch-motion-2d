"""Thao tác thật trên giao diện PyGame với màn hình giả lập."""

import os
from types import SimpleNamespace

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import numpy as np
import pygame as pg
import pytest

import main
from src.character.image_io import save_image
from src.character.mochi import MOCHI_JOINTS, mochi
from src.character.preparation import prepare_image
from src.editor import character_input, controls, joint_editor, mask_editor
from src.editor.workflow import edit_character
from src.motion.mouse import MouseSource
from src.motion.presets import PresetSource
from src.rigging.image_pose import JointEstimate
from src.rigging.mask_pose import REST_JOINTS
from src.stage.playback import run_app
from src.stage.session import StageSession
from src.ui import project_info
from src.ui.display import close_display
from src.ui.studio import SIZE, Studio
from tools.sample_drawings import draw_character


@pytest.fixture()
def screen():
    pg.init()
    yield pg.display.set_mode(SIZE)
    close_display()


def click(x, y):
    return pg.event.Event(pg.MOUSEBUTTONDOWN, pos=(x, y), button=1)


def key(code):
    return pg.event.Event(pg.KEYDOWN, key=code)


def events(monkeypatch, *frames):
    sequence = iter(frames)
    monkeypatch.setattr(pg.event, "get", lambda: next(sequence))


def test_depth_button_and_manual_camera_when_paused(screen, monkeypatch):
    app = StageSession(mochi(), MOCHI_JOINTS, sample=True)
    app.set_mode("obstacle")
    events(
        monkeypatch,
        [click(881, 745)],
        [key(pg.K_SPACE)],
        [click(279, 746)],
        [key(pg.K_d)],
        [key(pg.K_BACKSPACE)],
    )
    assert run_app(app, {"mouse": MouseSource(app)}) == "edit"
    assert app.view.enabled and app.view.yaw == 10
    assert app.frame_no == 1 and len(app.game.obstacles) == 1


def test_scaled_home_click_and_help(screen, monkeypatch):
    screen = pg.display.set_mode((600, 480))  # thêm 48 px lề trên
    # Tâm nút Dùng mẫu Mochi ở (845, 559) trong bố cục 1200 × 768.
    events(monkeypatch, [key(pg.K_F1)], [click(423, 328)], [click(423, 328)])
    result, photo, origin = character_input.choose_character(screen)
    assert origin == "sample"
    assert not photo and np.array_equal(result, mochi())


def test_home_project_info_is_readable_and_outside_actions(screen, monkeypatch):
    ui = Studio(screen)
    labels = {}
    draw = project_info.label

    def capture(surface, text, *args, **kwargs):
        rect = draw(surface, text, *args, **kwargs)
        assert project_info.PANEL.contains(rect)
        assert not any(rect.colliderect(other) for other in labels.values())
        labels[text] = rect
        return rect

    monkeypatch.setattr(project_info, "label", capture)
    character_input.welcome(ui)
    assert all(line in labels for line in project_info.TITLE_LINES)
    assert len(project_info.MEMBERS) == 3
    for name, student_id in project_info.MEMBERS:
        assert labels[name].centery == labels[student_id].centery
        assert labels[name].right < labels[student_id].left
    assert not any(project_info.PANEL.colliderect(rect) for rect in ui.controls.values())


def test_paint_color_history_and_back_from_mask(screen, monkeypatch):
    enter = key(pg.K_RETURN)
    events(
        monkeypatch,
        [enter],
        [click(955, 442), click(292, 240), key(pg.K_z), key(pg.K_y), enter],
        [key(pg.K_BACKSPACE)],
        [click(322, 280), enter],
        [enter],
        [enter],
    )
    project = edit_character(screen)
    image = project.prepared.drawing
    assert project.origin == "draw"
    assert tuple(image[90, 68]) == tuple(pg.Color(character_input.COLORS[1])[:3][::-1])
    assert image[130, 98].max() < 60


def test_hover_drag_and_reset_returns_to_initial_suggestion(screen, monkeypatch):
    p = prepare_image(mochi())
    estimate = JointEstimate(MOCHI_JOINTS, "Mochi", "Mẫu", ("elbow_l",))
    changed = {**MOCHI_JOINTS, "elbow_l": (99, 236)}
    monkeypatch.setattr(pg.mouse, "get_pos", lambda: (309, 384))
    events(
        monkeypatch,
        [click(309, 384)],
        [pg.event.Event(pg.MOUSEMOTION, pos=(322, 380), buttons=(1, 0, 0))],
        [key(pg.K_r), key(pg.K_RETURN)],
    )
    assert joint_editor.run_joint_screen(screen, p.drawing, p.mask, changed, estimate) == MOCHI_JOINTS


def test_keyboard_prefers_flagged_joint_and_undo_restores_drag(screen, monkeypatch):
    p = prepare_image(mochi())
    estimate = JointEstimate(MOCHI_JOINTS, "Mochi", "Mẫu", ("wrist_l",))
    events(
        monkeypatch,
        [click(309, 384), pg.event.Event(pg.MOUSEMOTION, pos=(325, 380), buttons=(1, 0, 0))],
        [pg.event.Event(pg.MOUSEBUTTONUP, pos=(325, 380), button=1), key(pg.K_z)],
        [pg.event.Event(pg.MOUSEMOTION, pos=(120, 400), buttons=(0, 0, 0)), key(pg.K_TAB)],
        [pg.event.Event(pg.KEYDOWN, key=pg.K_LEFT, mod=pg.KMOD_SHIFT), key(pg.K_UP)],
        [key(pg.K_z), key(pg.K_y), key(pg.K_RETURN)],
    )
    result = joint_editor.run_joint_screen(screen, p.drawing, p.mask, MOCHI_JOINTS.copy(), estimate)
    assert result == {**MOCHI_JOINTS, "wrist_l": (49, 235)}


def test_back_to_mask_preserves_manual_edits_on_remaining_pixels(screen, monkeypatch):
    from src.character.project import open_character

    project = open_character()
    events(
        monkeypatch,
        [key(pg.K_TAB), key(pg.K_RIGHT), key(pg.K_BACKSPACE)],
        [pg.event.Event(pg.MOUSEBUTTONDOWN, pos=(424, 288), button=3), key(pg.K_RETURN)],
        [key(pg.K_RETURN)],
    )
    updated = edit_character(screen, project, mask_first=False)
    assert updated.joints["hip"] == (201, 314) and not updated.prepared.mask[150, 200]
    updated.prepared.mask[314, 201] = 0
    updated.detect()
    assert updated.joints["hip"] == MOCHI_JOINTS["hip"]


def test_pause_background_and_edit_button(screen, monkeypatch):
    app = StageSession(mochi(), MOCHI_JOINTS)
    original = app.bg.copy()
    events(monkeypatch, [click(914, 302)], [click(1121, 668)], [], [click(1005, 581)], [click(950, 672)])
    result = run_app(app, {"mouse": MouseSource(app), "preset": PresetSource(app)})
    assert app.mode == "whack" and result == "edit"
    assert app.frame_no == 2 and app.scene == "sunset" and not np.array_equal(original, app.bg)


def test_import_background_switch_and_save_after_edit(screen, monkeypatch, tmp_path):
    from src.character import storage
    from src.character.project import open_character

    project = open_character()
    monkeypatch.setattr(storage, "SAVED_CHARACTERS", tmp_path)
    first, second = tmp_path / "biển.png", tmp_path / "rừng.png"
    save_image(first, np.full((12, 16, 3), (40, 70, 91), np.uint8))
    save_image(second, np.full((16, 12, 3), (61, 125, 37), np.uint8))
    monkeypatch.setattr("src.stage.background_picker.select_path", lambda **kw: str(first))
    args = SimpleNamespace(export=None, auto=None, source="mouse", mode="obstacle")
    drop = pg.event.Event(pg.DROPFILE, file=str(second))
    events(monkeypatch, [click(1090, 519)], [drop], [drop], [key(pg.K_BACKSPACE)])
    assert main._play_project(project, args) == "edit"
    assert len(project.backgrounds) == 2
    assert project.scene == project.backgrounds[1]
    assert project.mode == "obstacle"
    events(monkeypatch, [key(pg.K_RETURN)])
    project = edit_character(screen, project, mask_first=False)
    events(
        monkeypatch,
        [click(902, 578)],  # xem lại các phông trước đó
        [click(946, 578)],  # hoàng hôn
        [click(1092, 578)],  # ảnh biển
        [click(1019, 669)],
        [key(pg.K_HOME)],
    )
    assert main._play_project(project, args) == "home"
    restored = storage.load_character(next(tmp_path.glob("*.sketchmotion")))
    assert np.all(restored.scene.bgr == (40, 70, 91))


def test_background_shortcut_cancel_and_bad_drop_keep_previous_scene(screen, monkeypatch, tmp_path):
    path = tmp_path / "tường.png"
    save_image(path, np.full((18, 24, 3), (72, 42, 154), np.uint8))
    broken = tmp_path / "lỗi.jpg"
    broken.write_bytes(b"")
    picks = iter([str(path), ""])
    monkeypatch.setattr("src.stage.background_picker.select_path", lambda **kw: next(picks))
    app = StageSession(mochi(), MOCHI_JOINTS)
    app.set_mode("whack")
    game = app.game
    events(
        monkeypatch,
        [key(pg.K_b)],
        [key(pg.K_b)],
        [pg.event.Event(pg.DROPFILE, file=str(broken))],
        [key(pg.K_HOME)],
    )
    run_app(app, {"mouse": MouseSource(app)})
    assert np.all(app.bg == (72, 42, 154))
    assert app.game is game and app.frame_no == 3


def test_no_glove_left_behind_when_lowering_arms():
    app = StageSession(mochi(), MOCHI_JOINTS)
    app.set_mode("obstacle")
    app.step(*MouseSource(app).get(app, 0, None, {}))
    # Dải ngang chứa hai tay ở tư thế gốc, dưới phần râu mèo.
    y = round(app.joints["shoulder_l"][1])
    outside = app.last_alpha[y - 35 : y + 35]
    assert app.mask[201:271, :90].any() and app.mask[201:271, 310:].any()
    assert not outside[:, :290].any()
    assert not outside[:, 510:].any()
    assert outside[:, 350:450].any()


def test_sample_layers_follow_input_and_respect_mask_edits():
    p = prepare_image(mochi())
    app = StageSession(p.drawing, MOCHI_JOINTS, p.mask, sample=True)
    app.step({}, MOCHI_JOINTS["hip"], set())
    assert len(app.parts) == 10
    diff = np.abs(app.last_alpha[:500, :400].astype(int) - p.drawing[..., 3])
    # Hai lần raster hóa SVG có sai số khử răng cưa tại biên găng tay.
    assert np.array_equal(app.last_alpha[:500, :400] > 0, p.mask > 0)
    assert diff.mean() < 0.001
    p.mask[130:150, 180:200] = 0
    app.update_mask(p.mask)
    app.step({}, MOCHI_JOINTS["hip"], set())
    assert not app.last_alpha[130:150, 180:200].any()


def test_complete_sample_flow(monkeypatch):
    enter = key(pg.K_RETURN)
    events(
        monkeypatch,
        [key(pg.K_m)],
        [enter],
        [enter],
        [],
        [key(pg.K_2)],
        [key(pg.K_3)],
        [key(pg.K_BACKSPACE)],
        [enter],
        [],
        [pg.event.Event(pg.QUIT)],
    )
    main.main([])
    assert not pg.display.get_init()


@pytest.mark.parametrize("y, photo", [(338, False), (494, True)])
def test_welcome_picture_buttons(screen, monkeypatch, y, photo):
    monkeypatch.setattr(character_input, "_open", lambda *_: mochi())
    events(monkeypatch, [click(253, y)])
    _, filtered, origin = character_input.choose_character(screen)
    assert filtered is photo and origin == "file"


def test_open_sample_from_illustration(screen, monkeypatch):
    events(monkeypatch, [click(807, 289)])
    _, _, origin = character_input.choose_character(screen)
    assert origin == "sample"


def test_pointer_on_stage_and_shortcut_panel(screen, monkeypatch):
    app = StageSession(mochi(), MOCHI_JOINTS, sample=True)
    mouse = MouseSource(app)
    seen = []
    real_get = mouse.get

    def sample(app, time, pos, keys):
        seen.append(pos)
        return real_get(app, time, pos, keys)

    monkeypatch.setattr(mouse, "get", sample)
    monkeypatch.setattr(pg.mouse, "get_pos", lambda: (524, 400))
    events(monkeypatch, [], [key(pg.K_F1)], [click(1001, 350)], [pg.event.Event(pg.QUIT)])
    run_app(app, {"mouse": mouse, "preset": PresetSource(app)})
    assert app.mode == "preview"
    assert seen == [(500, 300), (500, 300)]


@pytest.mark.parametrize(
    "mode, paused, exit_event",
    [
        ("preview", False, click(969, 38)),
        ("whack", True, click(349, 426)),
        ("obstacle", True, key(pg.K_HOME)),
        ("preview", True, click(125, 38)),
    ],
)
def test_return_home_from_stage(screen, monkeypatch, mode, paused, exit_event):
    app = StageSession(mochi(), MOCHI_JOINTS, sample=True)
    app.set_mode(mode)
    events(monkeypatch, [], [key(pg.K_SPACE)] if paused else [], [exit_event])
    assert run_app(app, {"mouse": MouseSource(app)}) == "home"
    assert pg.display.get_init()
    assert app.frame_no == (1 if paused else 2)


def test_pause_buttons_scaled_then_choose_another_character(monkeypatch):
    # Giống cửa sổ khi Windows hiển thị ở tỷ lệ 125%.
    def open_window():
        pg.init()
        return pg.display.set_mode((1500, 960))

    monkeypatch.setattr("src.ui.studio.window", open_window)
    opened = []
    welcome = character_input.welcome

    def track_welcome(ui):
        opened.append(ui.screen.get_size())
        welcome(ui)

    monkeypatch.setattr(character_input, "welcome", track_welcome)
    enter = key(pg.K_RETURN)
    events(
        monkeypatch,
        [],
        [key(pg.K_SPACE)],
        [click(624, 533)],
        [key(pg.K_SPACE)],
        [click(436, 533)],
        [key(pg.K_m)],
        [enter],
        [enter],
        [],
        [pg.event.Event(pg.QUIT)],
    )
    main.main(["--sample"])
    assert opened == [(1500, 960)]


@pytest.mark.parametrize(
    "fn,args", [(mask_editor.run_mask_screen, ()), (joint_editor.run_joint_screen, (MOCHI_JOINTS,))]
)
def test_home_from_editors(screen, monkeypatch, fn, args):
    p = prepare_image(mochi())
    events(monkeypatch, [click(969, 38)])
    with pytest.raises(controls.ToHome):
        fn(screen, p.drawing, p.mask, *args)


def test_home_from_drawing_screen(screen, monkeypatch):
    events(monkeypatch, [click(969, 38)], [key(pg.K_m)])
    _, _, origin = character_input.choose_character(screen, start=False)
    assert origin == "sample"


def test_game_loop_switches_modes_and_only_opens_camera_on_request(monkeypatch):
    app = StageSession(draw_character(), REST_JOINTS)
    seen, opened = [], []
    e = pg.event.Event
    events = iter(
        [
            [],
            [e(pg.KEYDOWN, key=pg.K_2)],
            [e(pg.KEYDOWN, key=pg.K_3), e(pg.KEYDOWN, key=pg.K_TAB)],
            [e(pg.KEYDOWN, key=pg.K_TAB)],
            [e(pg.QUIT)],
        ]
    )
    monkeypatch.setattr(pg.event, "get", lambda: next(events))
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


def test_save_from_stage_and_reopen_from_home(screen, monkeypatch, tmp_path):
    from src.character import storage
    from src.character.project import open_character

    monkeypatch.setattr(storage, "SAVED_CHARACTERS", tmp_path)
    project = open_character()
    project.joints["wrist_l"] = (71, 211)
    events(
        monkeypatch,
        [pg.event.Event(pg.KEYDOWN, key=pg.K_s, mod=pg.KMOD_CTRL)],
        [click(1019, 669)],
        [key(pg.K_HOME)],
    )
    args = SimpleNamespace(export=None, auto=None, source="mouse", mode="preview")
    assert main._play_project(project, args) == "home"
    paths = list(tmp_path.glob("*.sketchmotion"))
    assert len(paths) == 2
    monkeypatch.setattr(character_input, "_select_path", lambda saved: str(paths[0]))
    events(monkeypatch, [key(pg.K_l)], [key(pg.K_RETURN)])
    loaded = edit_character(screen)
    assert loaded.joints == project.joints
    events(monkeypatch, [pg.event.Event(pg.DROPFILE, file=str(paths[1]))], [key(pg.K_RETURN)])
    assert edit_character(screen).joints == project.joints
