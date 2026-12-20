"""Chạy thử toàn bộ quy trình và lưu ảnh kết quả vào outputs/previews/."""

import cv2
import numpy as np

from src.paths import PREVIEWS, prepare_local_dirs
from src.preprocessing.foreground import character_mask, make_rgba
from src.rigging.skeleton import Skeleton
from src.rigging.parts import cut_parts
from src.compositing.layers import render_character
from src.motion.actions import bend_elbow, wave_right_arm
from tests.helpers import REST_JOINTS, draw_character


def label(img, text):
    out = img.copy()
    cv2.putText(out, text, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    return out


def main():
    prepare_local_dirs()
    drawing = draw_character()                              # 1. hình vẽ trên giấy
    mask = character_mask(drawing)                          # 2. tách nền
    rgba = make_rgba(drawing, mask)
    skel = Skeleton(REST_JOINTS)                            # 3. dựng xương
    parts = cut_parts(rgba, skel)                           #    cắt 10 ảnh con

    bg = np.full(drawing.shape, (60, 40, 40), np.uint8)     # nền ảo tối màu
    frames = [label(drawing, "1. Hinh ve"),
              label(cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR), "2. Mat na")]

    j, d = skel.pose()                                      # 4. tư thế gốc
    frames.append(label(render_character(parts, skel, j, d, bg)[0], "3. Tu the goc"))

    for t, name in [(0.785, "4. Tay duoi thang"), (2.356, "5. Khuyu gap len")]:
        j, d = skel.pose(bend_elbow(t))                     # 5. động tác gập khuỷu
        frames.append(label(render_character(parts, skel, j, d, bg)[0], name))

    angles = wave_right_arm(0.4)                            # 6. vẫy tay + dịch sang phải
    j, d = skel.pose(angles, root=(240, 300))
    frames.append(label(render_character(parts, skel, j, d, bg)[0], "6. Vay tay + dich"))

    cv2.imwrite(str(PREVIEWS / "demo.png"), np.hstack(frames))
    print("Đã lưu", PREVIEWS / "demo.png")


if __name__ == "__main__":
    main()
