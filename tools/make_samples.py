"""Tạo dữ liệu mẫu trong assets/samples/ (chạy:  python -m tools.make_samples)."""

import json
import math

import cv2

from src.app import SCENE
from src.paths import CHARACTERS, DRAWINGS, MOTIONS
from src.preprocessing.pipeline import prepare_image
from src.rigging.auto_joints import suggest_joints
from src.samples import draw_character, make_paper_photo


def main():
    for folder in (DRAWINGS, CHARACTERS, MOTIONS):
        folder.mkdir(parents=True, exist_ok=True)

    drawing = draw_character()
    cv2.imwrite(str(DRAWINGS / "sample_character.png"), drawing)
    cv2.imwrite(str(DRAWINGS / "sample_paper_photo.jpg"), make_paper_photo(drawing))
    pencil = draw_character(ink=(110, 110, 110))                 # nét bút chì nhạt
    cv2.imwrite(str(DRAWINGS / "sample_pencil_photo.jpg"), make_paper_photo(pencil, seed=1))

    prepared = prepare_image(drawing)
    prepared.export(CHARACTERS, suggest_joints(prepared.mask), SCENE,
                    prefix="sample_character", include_inputs=False)

    frames = [{"upper_arm_r": -60.0, "forearm_r": round(-90 + 30 * math.sin(2 * math.pi * i / 30), 1)}
              for i in range(30)]                                  # vẫy tay, 1 chu kỳ = 1 giây
    (MOTIONS / "wave_right_arm.json").write_text(
        json.dumps({"fps": 30, "frames": frames}, indent=1), encoding="utf-8")
    print("Đã tạo dữ liệu mẫu tại", DRAWINGS.parent)


if __name__ == "__main__":
    main()
