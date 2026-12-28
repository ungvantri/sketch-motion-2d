"""SketchMotion. Chạy python main.py hoặc xem tùy chọn bằng --help."""

import argparse
import sys
from contextlib import ExitStack
from functools import partial
from pathlib import Path

import cv2

from src.character.project import open_character
from src.character.storage import EXTENSION, load_character, save_character
from src.character.view_generation import ViewJob, load_views
from src.games.autoplayer import BotSource
from src.motion.mouse import MouseSource
from src.motion.presets import PRESETS, SPEEDS, PresetSource, load_motion
from src.motion.video import VIDEO_EXTENSIONS, VideoSource
from src.motion.webcam import WebcamSource
from src.paths import MOCHI_IMAGE, MOTIONS, PREVIEWS, WEBCAM_MODEL
from src.rendering.views import ANGLES
from src.stage.headless import run_headless
from src.stage.session import MODES, SCENE, StageSession

MOTION = MOTIONS / "wave_right_arm.json"


def _check_models():
    """Kiểm tra cả chín mô hình ngoại tuyến, không mở webcam."""
    import numpy as np

    from src.character.subject_mask import _details, subject_mask
    from src.motion.webcam_tracking import PoseDetector
    from src.rendering.compositor import alpha_over
    from src.rigging.arm_parsing import _arm_scores, _clothing_scores
    from tools.download_body import GENERATOR_SHA256, MODEL
    from tools.download_views import verify as verify_views
    from tools.model_download import valid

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
    verify_views()
    print("Stable Zero123 OK (đã kiểm tra cấu hình và trọng số)")
    if not valid(MODEL, GENERATOR_SHA256):
        raise ValueError("Thiếu hoặc sai trọng số FOMM. Chạy lại CaiDatVaChay.bat.")
    app = StageSession(drawing, project.joints, project.prepared.mask)
    try:
        if not app.start_body() or not app.body.ready(wait=True):
            raise ValueError("Không nạp được FOMM. Chạy lại CaiDatVaChay.bat.")
        pose = PresetSource(app, selected="wave").get(app, 0.5, None, {})
        app.step(*pose)
        if app.body.failed or app.body.last_output is None:
            raise ValueError("Bộ sinh TaiChi không trả về khung hình.")
        print("FOMM TaiChi OK (đã dựng một tư thế vẫy tay)")
    finally:
        app.close_body()


def _play_project(project, args):
    prepared, estimate, joints = project.prepared, project.estimate, project.joints
    if args.export:
        prepared.export(args.export, joints, SCENE, estimate=estimate)
    app = StageSession(
        prepared.drawing,
        joints,
        prepared.mask,
        sample=project.origin == "sample",
        prepared=prepared,
        part_edits=project.part_edits,
        seed=0 if args.auto or getattr(args, "video", None) else None,
    )
    app.set_scene(project.scene)
    app.motion_video = project.motion_video or getattr(args, "motion_video", None)
    app.set_mode(project.mode or args.mode or ("whack" if args.auto else "preview"))
    if getattr(args, "body_ai", False):
        app.set_mode("preview")
    if getattr(args, "generate_views", False) or getattr(args, "view", None) is not None:
        app.set_mode("preview")
        views = load_views(app.front_head)
        if not views and args.generate_views:
            job = ViewJob(app.front_head)
            try:
                views = job.future.result()
            finally:
                job.close()
        if views:
            app.install_views(views)
        elif args.view and not app.views:
            raise ValueError("Chưa có ảnh góc nghiêng. Thêm --generate-views để tạo.")
        app.set_view(args.view or 0, not args.head_only)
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
            stack.callback(app.close_body)
            if not app.start_body() or not app.body.ready(wait=True):
                app.close_body()
                if getattr(args, "body_ai", False):
                    raise ValueError("Không bật được tính năng làm mượt. Chạy lại CaiDatVaChay.bat.")
                print("Không chạy được bộ làm mượt. Đang dùng ghép lớp 2D.")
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
    ap.add_argument("--generate-views", action="store_true", help="tạo góc nhìn nếu chưa có trên máy")
    ap.add_argument("--body-ai", action="store_true", help="bắt buộc có FOMM khi xuất ảnh hoặc video trong Xem thử")
    ap.add_argument("--view", type=int, choices=ANGLES, help="hướng nhìn, số âm quay trái")
    ap.add_argument("--head-only", action="store_true", help="chỉ quay phần đầu")
    ap.add_argument("--preset", choices=[*PRESETS, "file"], help="chọn động tác mẫu")
    ap.add_argument("--speed", type=float, choices=SPEEDS, default=1.0, help="tốc độ động tác mẫu")
    ap.add_argument("--motion-video", type=Path, metavar="CLIP", help="lấy chuyển động từ video có người")
    ap.add_argument("--video", metavar="TỆP.mp4", help="xuất MP4 từ --auto hoặc một lượt --motion-video")
    ap.add_argument("--save", metavar="THƯ_MỤC", help="lưu ảnh chụp khi chạy --auto")
    ap.add_argument("--export", metavar="THƯ_MỤC", help="lưu ảnh, mặt nạ, RGBA, khớp và tỷ lệ")
    args = ap.parse_args(argv)
    if args.body_ai and (args.mode not in (None, "preview") or args.check_models
                         or not (args.auto or args.video)):
        ap.error("Dùng --body-ai với --auto hoặc --video trong Xem thử. Trên sân khấu, làm mượt tự bật.")
    if args.generate_views or args.view is not None or args.head_only:
        if args.mode not in (None, "preview") or args.check_models:
            ap.error("Góc nhìn chỉ dùng trong Xem thử.")
        if args.generate_views and not (args.auto or args.video):
            ap.error("Dùng --generate-views với --auto hoặc --video. Trên sân khấu, nhấn G để tạo.")
        if args.head_only and args.view is None:
            ap.error("--head-only cần --view.")
        args.mode = "preview"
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
