"""Tạo dữ liệu mẫu trong assets/samples/ (chạy:  python -m tools.make_samples)."""

import json
import math

import cv2

from src.paths import CHARACTERS, DRAWINGS, MOTIONS
from src.preprocessing.foreground import character_mask, make_rgba
from src.rigging.auto_joints import suggest_joints
from src.samples import REST_JOINTS, draw_character, make_paper_photo


def main():
    for folder in (DRAWINGS, CHARACTERS, MOTIONS):
        folder.mkdir(parents=True, exist_ok=True)

    drawing = draw_character()
    cv2.imwrite(str(DRAWINGS / "sample_character.png"), drawing)
    cv2.imwrite(str(DRAWINGS / "sample_paper_photo.jpg"), make_paper_photo(drawing))
    pencil = draw_character(ink=(110, 110, 110))                 # nét bút chì nhạt
    cv2.imwrite(str(DRAWINGS / "sample_pencil_photo.jpg"), make_paper_photo(pencil, seed=1))

    mask = character_mask(drawing)
    cv2.imwrite(str(CHARACTERS / "sample_character_rgba.png"), make_rgba(drawing, mask))
    joints = {k: [round(float(v[0]), 1), round(float(v[1]), 1)] for k, v in suggest_joints(mask).items()}
    (CHARACTERS / "sample_character_joints.json").write_text(
        json.dumps(joints, indent=1), encoding="utf-8")

    frames = [{"upper_arm_r": -60.0, "forearm_r": round(-90 + 30 * math.sin(2 * math.pi * i / 30), 1)}
              for i in range(30)]                                  # vẫy tay, 1 chu kỳ = 1 giây
    (MOTIONS / "wave_right_arm.json").write_text(
        json.dumps({"fps": 30, "frames": frames}, indent=1), encoding="utf-8")
    print("Đã tạo dữ liệu mẫu tại", DRAWINGS.parent)


if __name__ == "__main__":
    main()
