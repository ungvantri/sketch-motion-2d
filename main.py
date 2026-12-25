"""SketchMotion. Chạy python main.py hoặc xem tùy chọn bằng --help."""

import argparse
import sys
from contextlib import ExitStack
from functools import partial
from pathlib import Path

import cv2

from src.character.project import open_character
from src.character.storage import EXTENSION, load_character, save_character
from src.games.autoplayer import BotSource
from src.motion.mouse import MouseSource
from src.motion.presets import PRESETS, SPEEDS, PresetSource, load_motion
from src.motion.video import VIDEO_EXTENSIONS, VideoSource
from src.motion.webcam import WebcamSource
from src.paths import MOCHI_IMAGE, MOTIONS, PREVIEWS, WEBCAM_MODEL, prepare_local_dirs
from src.stage.headless import run_headless
from src.stage.session import MODES, SCENE, StageSession

MOTION = MOTIONS / "wave_right_arm.json"


def _check_models():
    """Kiểm tra mô hình ngoại tuyến, không mở webcam."""
    import numpy as np

    from src.character.subject_mask import _details, subject_mask
    from src.motion.webcam_tracking import PoseDetector
    from src.rendering.compositor import alpha_over
    from src.rigging.arm_parsing import _arm_scores, _clothing_scores

    project = open_character(MOCHI_IMAGE, auto=True)
    drawing = project.prepared.drawing
    from src.paths import SUBJECT_MODEL

    image = alpha_over(np.full_like(drawing[..., :3], 255), drawing)
    foreground = subject_mask(image, SUBJECT_MODEL)
    if not foreground[250, 200] or foreground[0, 0]:
        raise ValueError("U²-NetP chưa tách được nhân vật mẫu.")
    print("U²-NetP OK (tách chủ thể Mochi trên nền trắng)")
    fine = _details(image)
    if fine[250, 200] < 128 or fine[0, 0] > 127:
        raise ValueError("BiRefNet chưa tách được nhân vật mẫu.")
    print("BiRefNet Lite OK (tách ảnh độ phân giải cao)")
    rgba = project.prepared.rgba
    scores = _arm_scores(rgba.shape, rgba.tobytes())
    if scores is None or any(
        a is None or a.shape != rgba.shape[:2] or not np.isfinite(a).all() for a in scores
    ):
        raise ValueError("Không nhận được vùng tay và da từ BodyPix và MediaPipe.")
    print("BodyPix và MediaPipe Selfie Multiclass OK (phân biệt tay và quần áo)")
    clothes = _clothing_scores(rgba.shape, rgba.tobytes())
    if clothes is None or any(
        a.shape != rgba.shape[:2] or not np.isfinite(a).all() for a in clothes
    ):
        raise ValueError("SCHP chưa trả về bản đồ quần áo và cánh tay hợp lệ.")
    print("SCHP-LIP OK (phân vùng quần áo)")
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
    app = StageSession(
        prepared.drawing,
        joints,
        prepared.mask,
        sample=project.origin == "sample",
        part_edits=project.part_edits,
        seed=0 if args.auto or getattr(args, "video", None) else None,
    )
    app.set_scene(project.scene)
    app.motion_video = project.motion_video or getattr(args, "motion_video", None)
    app.set_mode(project.mode or args.mode or ("whack" if args.auto else "preview"))
    try:
        motion = load_motion(MOTION)
    except (OSError, ValueError) as error:
        if getattr(args, "preset", None) == "file":
            raise ValueError(f"Không đọc được động tác {MOTION.name}. {error}") from error
        if MOTION.exists():
            print(f"Bỏ qua động tác {MOTION.name}. {error}", file=sys.stderr)
        motion = None
        if project.preset == "file":
            project.preset = "auto"
    preset = PresetSource(app, motion, project.preset, project.speed)
    if args.auto or getattr(args, "video", None):
        with ExitStack() as stack:
            frames = args.auto
            if app.motion_video:
                source = VideoSource(app, app.motion_video)
                stack.callback(source.close)
                frames = frames or source.frames
            else:
                source = preset if app.mode == "preview" or args.source == "preset" else BotSource(app)
            text, saved = run_headless(
                app,
                source,
                frames,
                save_every=max(1, frames // 4),
                save_dir=args.save or (None if args.video else PREVIEWS),
                video=args.video,
            )
        print(estimate.method, "|", estimate.note, "|", text, "|", "video:" if args.video else "ảnh:", *saved)
        return None
    sources = {"mouse": MouseSource(app), "preset": preset}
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
        project.motion_video = app.motion_video if app.source == "video" else None
        project.preset, project.speed = preset.selected, preset.speed
    return action


def main(argv=None):
    ap = argparse.ArgumentParser(description="SketchMotion")
    inputs = ap.add_mutually_exclusive_group()
    inputs.add_argument("--image", help="ảnh đầu vào hoặc tệp nhân vật .sketchmotion")
    inputs.add_argument("--sample", action="store_true", help="dùng Mochi, bỏ qua chỉnh sửa")
    inputs.add_argument("--check-models", action="store_true", help="kiểm tra các mô hình, không mở webcam")
    ap.add_argument("--photo", action="store_true", help="hiệu chỉnh ánh sáng và lọc trung vị")
    ap.add_argument("--source", default="mouse", choices=["mouse", "preset", "webcam"])
    ap.add_argument("--auto", type=int, metavar="KHUNG", help="chạy không cửa sổ N khung hình")
    ap.add_argument("--mode", choices=MODES, help="chế độ ban đầu")
    ap.add_argument("--preset", choices=[*PRESETS, "file"], help="chọn động tác mẫu")
    ap.add_argument("--speed", type=float, choices=SPEEDS, default=1.0, help="tốc độ động tác mẫu")
    ap.add_argument("--motion-video", type=Path, metavar="CLIP", help="lấy chuyển động từ video có người")
    ap.add_argument("--video", metavar="TỆP.mp4", help="xuất MP4 từ --auto hoặc một lượt --motion-video")
    ap.add_argument("--save", metavar="THƯ_MỤC", help="lưu ảnh chụp khi chạy --auto")
    ap.add_argument("--export", metavar="THƯ_MỤC", help="lưu ảnh, mặt nạ, RGBA, khớp và tỷ lệ")
    args = ap.parse_args(argv)
    if args.auto is not None and args.auto <= 0:
        ap.error("--auto cần số khung hình lớn hơn 0.")
    if args.motion_video:
        if args.check_models or args.preset or args.speed != 1 or args.source != "mouse":
            ap.error("Khi dùng --motion-video, hãy bỏ --preset, --speed, --source và --check-models.")
        args.source = "video"
        args.mode = args.mode or "preview"
    if args.video and (not (args.auto or args.motion_video) or args.check_models):
        ap.error("--video cần --auto hoặc --motion-video và chế độ sân khấu.")
    if args.preset or args.speed != 1:
        args.source = "preset"
        args.mode = args.mode or "preview"
    elif args.video:
        args.mode = args.mode or "preview"
    if args.check_models:
        try:
            _check_models()
        except (ImportError, OSError, ValueError, RuntimeError, cv2.error) as err:
            ap.error(str(err))
        return
    prepare_local_dirs()
    try:
        saved = args.image and args.image.lower().endswith(EXTENSION)
        headless = bool(args.auto or args.video)
        if saved:
            project = load_character(args.image)
        elif args.sample or headless:
            project = open_character(args.image, photo=args.photo, auto=headless)
        else:
            project = None
        if project:
            project.preset, project.speed = args.preset or "auto", args.speed
        if headless:
            _play_project(project, args)
            return
        from src.editor.controls import ToHome
        from src.editor.workflow import edit_character
        from src.ui.display import close_display
        from src.ui.studio import window

        screen = window()
        action = "play" if args.sample else "edit" if saved else "mask"
        try:
            if args.image and not saved:
                from src.editor.mask_editor import process_image

                project = process_image(screen, open_character, args.image, photo=args.photo)
                project.preset, project.speed = args.preset or "auto", args.speed
            while action:
                if action == "home":
                    project = None
                if action != "play":
                    new_character = project is None
                    try:
                        project = edit_character(
                            screen, project, mask_first=action != "edit", photo=args.photo
                        )
                    except ToHome:
                        action = "home"
                        continue
                    if new_character:
                        project.preset, project.speed = args.preset or "auto", args.speed
                action = _play_project(project, args)
        finally:
            close_display()
    except (ImportError, OSError, ValueError, RuntimeError, cv2.error) as err:
        ap.error(str(err))


if __name__ == "__main__":
    # NUL trên Windows cũng trả về isatty() = True nhưng có thể dùng bảng mã cp1252.
    if hasattr(sys.stdout, "reconfigure") and (sys.platform == "win32" or not sys.stdout.isatty()):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) == 2 and not sys.argv[1].startswith("-"):
        if Path(sys.argv[1]).suffix.lower() in VIDEO_EXTENSIONS:
            main(["--sample", "--motion-video", sys.argv[1]])
        else:
            main(["--image", sys.argv[1]])
    else:
        main()
