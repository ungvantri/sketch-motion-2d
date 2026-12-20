"""SketchMotion - chạy:  python main.py [--sample | --image ẢNH] [--source mouse|preset|webcam]

  python main.py                  vẽ nhân vật bằng chuột -> sửa mặt nạ -> chỉnh khớp -> chơi
  python main.py --image a.jpg    dùng ảnh chụp hình vẽ (thêm --photo nếu ảnh chụp giấy có bóng)
  python main.py --sample         dùng nhân vật mẫu, bỏ qua các bước chỉnh
  python main.py --sample --auto 300 --mode whack --save outputs/previews
                                  chạy không cửa sổ 300 khung hình với người chơi tự động
"""

import argparse
import os
from pathlib import Path

import cv2

from src.app import MODES, App, run_app, run_headless
from src.motion.actions import load_motion
from src.paths import PREVIEWS, prepare_local_dirs
from src.preprocessing.foreground import character_mask
from src.preprocessing.image_input import load_image
from src.preprocessing.normalize import denoise, fix_lighting, resize_keep_ratio
from src.rigging.auto_joints import suggest_joints
from src.samples import REST_JOINTS, draw_character
from src.sources import BotSource, MouseSource, PresetSource, WebcamSource
from src.ui.screens import PREVIEW_SIZE, WORK_SIZE

MODEL = Path("assets/models/pose_landmarker_lite.task")
MOTION = Path("assets/samples/motions/wave_right_arm.json")


def build_character(args):
    """Trả về (ảnh nhân vật, mặt nạ, khớp). Có cửa sổ thì cho người dùng chỉnh từng bước."""
    interactive = not (args.sample or args.auto)
    screen = None
    if interactive:
        import pygame
        pygame.init()
        from src.ui import screens
        screen = pygame.display.set_mode(WORK_SIZE)

    if args.sample:
        drawing = draw_character()
    elif args.image:
        drawing, *_ = resize_keep_ratio(load_image(args.image), *WORK_SIZE)
    elif interactive:
        drawing = screens.run_drawing_screen(screen)
    else:
        drawing = draw_character()

    clean = denoise(fix_lighting(drawing)) if args.photo else drawing
    mask = character_mask(clean)
    try:
        joints = suggest_joints(mask)
    except ValueError as err:
        print("Không gợi ý được khớp tự động:", err, "-> dùng vị trí mặc định")
        joints = dict(REST_JOINTS)

    if interactive:
        screen = pygame.display.set_mode(PREVIEW_SIZE)
        mask = screens.run_mask_screen(screen, drawing, mask)
        joints = screens.run_joint_screen(screen, drawing, mask, joints)
    return drawing, mask, joints


def main():
    ap = argparse.ArgumentParser(description="SketchMotion")
    ap.add_argument("--image"), ap.add_argument("--photo", action="store_true")
    ap.add_argument("--sample", action="store_true")
    ap.add_argument("--source", default="mouse", choices=["mouse", "preset", "webcam"])
    ap.add_argument("--auto", type=int, metavar="KHUNG", help="chạy không cửa sổ N khung hình")
    ap.add_argument("--mode", default="whack", choices=MODES)
    ap.add_argument("--save", metavar="THƯ_MỤC", help="lưu ảnh chụp khi chạy --auto")
    args = ap.parse_args()
    prepare_local_dirs()

    drawing, mask, joints = build_character(args)
    app = App(drawing, joints, mask)
    if args.auto:
        app.set_mode(args.mode)
        out = args.save or str(PREVIEWS)
        os.makedirs(out, exist_ok=True)
        text, saved = run_headless(app, BotSource(app), args.auto, save_every=max(1, args.auto // 4), save_dir=out)
        print("Kết thúc:", text, "| ảnh:", *saved)
        return

    motion = load_motion(MOTION) if MOTION.exists() else None
    sources = {"mouse": MouseSource(app), "preset": PresetSource(app, motion)}
    try:
        sources["webcam"] = WebcamSource(app, MODEL)
    except Exception as err:                         # thiếu webcam / mô hình / mediapipe
        print("Webcam chưa dùng được:", err)
        if args.source == "webcam":
            args.source = "mouse"
    run_app(app, sources, first=args.source)


if __name__ == "__main__":
    main()
