"""Chụp các màn hình PyGame thật, sử dụng Mochi hoặc tệp cục bộ chỉ định."""

import argparse
import os
from functools import partial
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame as pg

from src.app import App, run_app
from src.app.character_setup import Project
from src.app.control_sources import MouseSource, PresetSource, WebcamSource
from src.motion.tracking import PREVIEW_LANDMARKS
from src.paths import OUTPUTS, WEBCAM_MODEL
from src.preprocessing.image_input import load_image
from src.preprocessing.pipeline import prepare_image
from src.samples import REST_JOINTS, draw_character, mochi
from src.ui import screens
from src.ui.display import close_display
from src.ui.editor import DrawingCanvas
from src.ui.studio import SIZE, Studio


def simulated_camera():
    """Ảnh và mốc mô phỏng để chụp giao diện, không truy cập thiết bị."""
    model = App(draw_character(), REST_JOINTS)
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

    def confirm(fn, *args):
        enter = pg.event.Event(pg.KEYDOWN, key=pg.K_RETURN)
        with patch("pygame.event.get", return_value=[enter]):
            fn(screen, *args)

    try:
        screens.welcome(Studio(screen))
        save("welcome")
        screens._draw_tools(Studio(screen), DrawingCanvas(*screens.WORK_SIZE), 0, 6, False)
        save("drawing")
        confirm(screens.run_mask_screen, p.drawing, p.mask, p.bounds)
        save("mask")
        confirm(screens.run_joint_screen, p.drawing, p.mask, project.joints, project.estimate)
        save("skeleton")
        app = App(p.drawing, project.joints, p.mask, sample=path is None)
        app.set_mode("obstacle")
        app.frame_no = 1
        for x, y in ((146, 277), (596, 148), (656, 451)):
            app.game.spawn(x)
            app.game.obstacles[-1]["y"] = y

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
                webcam_factory=partial(WebcamSource, app, WEBCAM_MODEL) if WEBCAM_MODEL.is_file() else None,
            )
        app.set_mode("preview")
        with (
            patch("src.app.control_sources.PoseTracker") as tracker,
            patch("pygame.event.get", side_effect=[[], [pg.event.Event(pg.QUIT)]]),
        ):
            tracker.return_value.read.return_value = simulated_camera()
            run_app(
                app,
                {"mouse": MouseSource(app), "preset": PresetSource(app)},
                first="webcam",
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
