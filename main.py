"""SketchMotion. Chạy python main.py hoặc xem tùy chọn bằng --help."""

import argparse
import sys
from functools import partial

import cv2

from src.character.project import open_character
from src.character.storage import EXTENSION, load_character, save_character
from src.games.autoplayer import BotSource
from src.motion.mouse import MouseSource
from src.motion.presets import PresetSource, load_motion
from src.motion.webcam import WebcamSource
from src.paths import MOCHI_IMAGE, MOTIONS, PREVIEWS, WEBCAM_MODEL, prepare_local_dirs
from src.stage.headless import run_headless
from src.stage.session import MODES, SCENE, StageSession

MOTION = MOTIONS / "wave_right_arm.json"


def _check_models():
    """Chạy suy luận ngoại tuyến qua đúng hai đường xử lý, không mở webcam."""
    import numpy as np

    from src.motion.webcam_tracking import PoseDetector

    project = open_character(MOCHI_IMAGE, auto=True)
    if project.estimate.method != "RTMPose":
        raise ValueError(f"RTMPose-M chưa sẵn sàng. {project.estimate.note}")
    print(f"RTMPose-M OK ({len(project.joints)} khớp trên Mochi)")
    detector = PoseDetector(WEBCAM_MODEL)
    try:
        _, points = detector.detect(np.zeros((240, 320, 3), np.uint8))
        if points:
            raise ValueError("MediaPipe nhận nhầm người trên ảnh trống.")
        print("MediaPipe Pose Landmarker Lite OK (ảnh trống, không mở webcam)")
    finally:
        detector.close()


def _play_project(project, args):
    prepared, estimate, joints = project.prepared, project.estimate, project.joints
    if args.export:
        prepared.export(args.export, joints, SCENE, estimate=estimate)
    app = StageSession(prepared.drawing, joints, prepared.mask, sample=project.origin == "sample")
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
    webcam = partial(WebcamSource, app, WEBCAM_MODEL)
    from src.stage.playback import run_app

    action = run_app(
        app,
        sources,
        first=project.source or args.source,
        webcam_factory=webcam,
        save=partial(save_character, project),
        backgrounds=project.backgrounds,
    )
    if action == "edit":
        project.scene, project.mode, project.source = app.scene, app.mode, app.source
    return action


def main(argv=None):
    ap = argparse.ArgumentParser(description="SketchMotion")
    inputs = ap.add_mutually_exclusive_group()
    inputs.add_argument("--image", help="ảnh đầu vào hoặc tệp nhân vật .sketchmotion")
    inputs.add_argument("--sample", action="store_true", help="dùng Mochi, bỏ qua chỉnh sửa")
    inputs.add_argument("--check-models", action="store_true", help="kiểm tra hai mô hình, không mở webcam")
    ap.add_argument("--photo", action="store_true", help="hiệu chỉnh ánh sáng và lọc trung vị")
    ap.add_argument("--source", default="mouse", choices=["mouse", "preset", "webcam"])
    ap.add_argument("--auto", type=int, metavar="KHUNG", help="chạy không cửa sổ N khung hình")
    ap.add_argument("--mode", choices=MODES, help="chế độ ban đầu")
    ap.add_argument("--save", metavar="THƯ_MỤC", help="lưu ảnh chụp khi chạy --auto")
    ap.add_argument("--export", metavar="THƯ_MỤC", help="lưu ảnh, mặt nạ, RGBA, khớp và tỷ lệ")
    args = ap.parse_args(argv)
    if args.auto is not None and args.auto <= 0:
        ap.error("--auto cần số khung hình lớn hơn 0.")
    if args.check_models:
        try:
            _check_models()
        except (ImportError, OSError, ValueError, RuntimeError, cv2.error) as err:
            ap.error(str(err))
        return
    prepare_local_dirs()
    try:
        saved = args.image and args.image.lower().endswith(EXTENSION)
        if saved:
            project = load_character(args.image)
        elif args.image or args.sample or args.auto:
            project = open_character(args.image, photo=args.photo, auto=bool(args.auto))
        else:
            project = None
        if args.auto:
            _play_project(project, args)
            return
        from src.editor.controls import ToHome
        from src.editor.workflow import edit_character
        from src.ui.display import close_display
        from src.ui.studio import window

        screen = window()
        action = "play" if args.sample else "edit" if saved else "mask"
        try:
            while action:
                if action == "home":
                    project = None
                if action != "play":
                    try:
                        project = edit_character(
                            screen, project, mask_first=action != "edit", photo=args.photo
                        )
                    except ToHome:
                        action = "home"
                        continue
                action = _play_project(project, args)
        finally:
            close_display()
    except (OSError, ValueError, cv2.error) as err:
        ap.error(str(err))


if __name__ == "__main__":
    # NUL trên Windows cũng trả về isatty() = True nhưng có thể dùng bảng mã cp1252.
    if hasattr(sys.stdout, "reconfigure") and (sys.platform == "win32" or not sys.stdout.isatty()):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) == 2 and not sys.argv[1].startswith("-"):
        main(["--image", sys.argv[1]])
    else:
        main()
