"""SketchMotion. Chạy python main.py hoặc xem tùy chọn bằng --help."""

import argparse
from dataclasses import dataclass
from functools import partial

import cv2
import numpy as np

from src.app import MODES, SCENE, App, run_app, run_headless
from src.motion.actions import load_motion
from src.paths import ASSETS, MOTIONS, PREVIEWS, prepare_local_dirs
from src.preprocessing.image_input import load_image
from src.preprocessing.pipeline import PreparedImage, prepare_image
from src.rigging.pose_model import JointEstimate, estimate_joints
from src.samples import MOCHI_JOINTS, mochi
from src.sources import BotSource, MouseSource, PresetSource, WebcamSource
from src.ui.scenery import DEFAULT_SCENE

MODEL = ASSETS / "models" / "pose_landmarker_lite.task"
MOTION = MOTIONS / "wave_right_arm.json"


@dataclass
class Project:
    prepared: PreparedImage
    origin: str
    estimate: JointEstimate | None = None
    joints: dict | None = None
    scene: str = DEFAULT_SCENE
    mode: str | None = None
    source: str | None = None

    def detect(self):
        if self.origin == "sample":
            self.estimate = JointEstimate(dict(MOCHI_JOINTS), "Mochi", "Khớp của nhân vật mẫu")
        else:
            self.estimate = estimate_joints(self.prepared.drawing, self.prepared.mask)
        self.joints = self.estimate.joints.copy()


def _prepare(original, photo):
    item = prepare_image(original, photo=photo)
    if item.drawing.shape[2] == 4 and not np.any(item.drawing[..., 3]):
        raise ValueError("Ảnh trong suốt hoàn toàn. Hãy chọn ảnh có nhân vật.")
    return item


def _edit(screen, project=None, mask_first=True, photo=False):
    """Quay lại từ sân khấu giữ nguyên ảnh nguồn, mặt nạ và khớp đã kéo."""
    from src.ui import screens

    draft = None
    while True:
        if project is None:
            original, filtered, origin = screens.choose_character(
                screen, photo=photo, start=draft is None, previous=draft
            )
            project = Project(_prepare(original, filtered), origin)
            mask_first = True
        prepared = project.prepared
        if mask_first:
            before = prepared.mask.copy()
            mask = screens.run_mask_screen(
                screen,
                prepared.drawing,
                prepared.mask,
                prepared.bounds,
                prepared.cleaned if prepared.photo else None,
            )
            if mask is None:
                draft = prepared.original if project.origin == "draw" else None
                project = None
                continue
            if project.estimate is None or not np.array_equal(before, mask):
                prepared.mask = mask
                screens.show_detection(screen)
                project.detect()
        result = screens.run_joint_screen(
            screen, prepared.drawing, prepared.mask, project.joints, project.estimate
        )
        if result is not None:
            project.joints = result
            return project
        mask_first = True


def _open_character(args):
    sample = not args.image
    prepared = _prepare(mochi() if sample else load_image(args.image), args.photo)
    if args.auto and not np.any(prepared.mask):
        raise ValueError("Mặt nạ trống. Kiểm tra ảnh hoặc mở trình sửa mặt nạ.")
    project = Project(prepared, "sample" if sample else "file")
    if args.auto or args.sample:
        project.detect()
    return project


def _play_project(project, args):
    prepared, estimate, joints = project.prepared, project.estimate, project.joints
    if args.export:
        prepared.export(args.export, joints, SCENE, estimate=estimate)
    app = App(prepared.drawing, joints, prepared.mask, sample=project.origin == "sample")
    app.set_scene(project.scene)
    app.set_mode(project.mode or args.mode or ("whack" if args.auto else "preview"))
    if args.auto:
        source = PresetSource(app) if app.mode == "preview" else BotSource(app)
        text, saved = run_headless(
            app, source, args.auto, save_every=max(1, args.auto // 4), save_dir=args.save or PREVIEWS
        )
        print(estimate.method, "|", estimate.note, "|", text, "| ảnh:", *saved)
        return None
    motion = load_motion(MOTION) if MOTION.exists() else None
    sources = {"mouse": MouseSource(app), "preset": PresetSource(app, motion)}
    webcam = partial(WebcamSource, app, MODEL) if MODEL.is_file() or args.source == "webcam" else None
    action = run_app(app, sources, first=project.source or args.source, webcam_factory=webcam)
    if action == "edit":
        project.scene, project.mode, project.source = app.scene, app.mode, app.source
    return action


def main(argv=None):
    ap = argparse.ArgumentParser(description="SketchMotion")
    inputs = ap.add_mutually_exclusive_group()
    inputs.add_argument("--image", help="đường dẫn ảnh nhân vật")
    inputs.add_argument("--sample", action="store_true", help="dùng Mochi, bỏ qua chỉnh sửa")
    ap.add_argument("--photo", action="store_true", help="hiệu chỉnh ánh sáng và lọc trung vị")
    ap.add_argument("--source", default="mouse", choices=["mouse", "preset", "webcam"])
    ap.add_argument("--auto", type=int, metavar="KHUNG", help="chạy không cửa sổ N khung hình")
    ap.add_argument("--mode", choices=MODES, help="chế độ ban đầu")
    ap.add_argument("--save", metavar="THƯ_MỤC", help="lưu ảnh chụp khi chạy --auto")
    ap.add_argument("--export", metavar="THƯ_MỤC", help="lưu ảnh, mặt nạ, RGBA, khớp và tỷ lệ")
    args = ap.parse_args(argv)
    if args.auto is not None and args.auto <= 0:
        ap.error("--auto cần số khung hình lớn hơn 0.")
    prepare_local_dirs()
    try:
        project = _open_character(args) if args.image or args.sample or args.auto else None
        if args.auto:
            _play_project(project, args)
            return
        from src.ui import screens
        from src.ui.display import close_display
        from src.ui.studio import window

        screen = window()
        action = "play" if args.sample else "mask"
        try:
            while action:
                if action == "home":
                    project = None
                if action != "play":
                    try:
                        project = _edit(screen, project, mask_first=action != "edit", photo=args.photo)
                    except screens.ToHome:
                        action = "home"
                        continue
                action = _play_project(project, args)
        finally:
            close_display()
    except (OSError, ValueError, cv2.error) as err:
        ap.error(str(err))


if __name__ == "__main__":
    main()
