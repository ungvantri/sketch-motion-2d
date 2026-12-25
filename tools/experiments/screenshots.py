"""Chụp các màn hình PyGame thật, sử dụng Mochi hoặc tệp cục bộ chỉ định."""

import argparse
import os
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame as pg

from src.character.image_io import load_image
from src.character.mochi import mochi
from src.character.preparation import prepare_image
from src.character.project import Project
from src.character.storage import save_character
from src.editor import character_input, joint_editor, mask_editor
from src.editor.canvas import DrawingCanvas
from src.motion.mouse import MouseSource
from src.motion.presets import PresetSource, load_motion
from src.motion.webcam import WebcamSource
from src.motion.webcam_tracking import PREVIEW_LANDMARKS
from src.paths import MOTIONS, OUTPUTS, WEBCAM_MODEL
from src.rigging.mask_pose import REST_JOINTS
from src.stage.playback import run_app
from src.stage.session import StageSession
from src.ui.display import close_display
from src.ui.studio import SIZE, Studio
from tools.sample_drawings import draw_character


def simulated_camera():
    """Ảnh và mốc mô phỏng để chụp giao diện, không truy cập thiết bị."""
    model = StageSession(draw_character(), REST_JOINTS)
    model.set_scene("sunset")
    angles = {"upper_arm_r": -30, "forearm_r": -85, "upper_arm_l": 145, "forearm_l": 120}
    frame, _ = model.step(angles, (400, 322), set())
    joints = dict(model.joints)
    joints["nose"] = (400, 152)
    points = {
        name: ((x / model.W, y / model.H), 1.0)
        for name, (x, y) in joints.items()
        if name in PREVIEW_LANDMARKS.values()
    }
    return frame, points


def capture(directory, path=None):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    original = mochi() if path is None else load_image(path)
    p = prepare_image(original)
    project = Project(p, "sample" if path is None else "file")
    project.detect()
    pg.init()
    screen = pg.display.set_mode(SIZE)

    def save(name):
        pg.image.save(screen, str(directory / (name + ".png")))

    def confirm(fn, *args, **kwargs):
        enter = pg.event.Event(pg.KEYDOWN, key=pg.K_RETURN)
        with patch("pygame.event.get", return_value=[enter]):
            fn(screen, *args, **kwargs)

    try:
        character_input.welcome(Studio(screen))
        save("welcome")
        character_input.draw_canvas(Studio(screen), DrawingCanvas(*character_input.WORK_SIZE), 0, 6, False)
        save("drawing")
        confirm(mask_editor.run_mask_screen, p.drawing, p.mask, p.bounds)
        save("mask")
        edits = p.mask.copy()
        edits.fill(0)
        confirm(joint_editor.run_joint_screen, p.drawing, p.mask, project.joints, project.estimate,
                part_edits=edits)
        save("skeleton")
        confirm(joint_editor.edit_parts, p.drawing, p.mask, project.joints, edits)
        save("parts")
        app = StageSession(p.drawing, project.joints, p.mask, sample=path is None)
        app.set_mode("obstacle")
        app.frame_no = 1
        for x, y in ((146, 277), (596, 148), (656, 451)):
            app.game.spawn(x, shield=x == 596)
            app.game.obstacles[-1]["y"] = y
        app.game.warning = (236, False)

        def stage_events():
            yield []
            save("stage")
            yield [pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE)]
            save("paused")
            yield [pg.event.Event(pg.QUIT)]

        with patch("pygame.event.get", side_effect=stage_events()):
            run_app(
                app,
                {"mouse": MouseSource(app), "preset": PresetSource(app)},
                save=partial(save_character, project),
                webcam_factory=partial(WebcamSource, app, WEBCAM_MODEL) if WEBCAM_MODEL.is_file() else None,
            )

        def key(code):
            return pg.event.Event(pg.KEYDOWN, key=code)

        def touches():
            if app.game and app.mode == "whack" and app.game.hits < 4:
                x, y = app.game.target
                return x + 24, y + 100
            return 0, 0

        def stage_demo():
            for _ in range(24):
                yield []
            save("whack")
            yield [key(pg.K_1)]
            yield [key(pg.K_m)]
            save("motions")
            yield [pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=(200, 458))]
            yield [key(pg.K_r)]
            for _ in range(20):
                yield []
            save("recording")
            yield [pg.event.Event(pg.QUIT)]

        app.set_mode("whack")
        motion = load_motion(MOTIONS / "wave_right_arm.json")
        with (
            TemporaryDirectory() as videos,
            patch("src.stage.recording.VIDEOS", Path(videos)),
            patch("pygame.mouse.get_pos", touches),
            patch("pygame.event.get", side_effect=stage_demo()),
        ):
            run_app(
                app,
                {"mouse": MouseSource(app), "preset": PresetSource(app, motion)},
                save=partial(save_character, project),
                webcam_factory=partial(WebcamSource, app, WEBCAM_MODEL),
            )
        app.set_mode("preview")
        with (
            patch("src.motion.webcam.PoseTracker") as tracker,
            patch("pygame.event.get", side_effect=[[], [pg.event.Event(pg.QUIT)]]),
        ):
            tracker.return_value.read.return_value = simulated_camera()
            run_app(
                app,
                {"mouse": MouseSource(app), "preset": PresetSource(app)},
                first="webcam",
                save=partial(save_character, project),
                webcam_factory=partial(WebcamSource, app, WEBCAM_MODEL),
            )
            save("webcam_simulated")
        print(directory, project.estimate.method, project.estimate.uncertain)
    finally:
        close_display()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", type=Path)
    parser.add_argument("--output", type=Path, default=OUTPUTS / "studio")
    args = parser.parse_args()
    capture(args.output, args.image)
