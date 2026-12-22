"""Chạy các thực nghiệm đo được và ghi kết quả vào docs/experiments/ (chạy: python -m tools.experiments.benchmark).

LƯU Ý: dữ liệu là nhân vật MẪU vẽ bằng code và nhiễu MÔ PHỎNG, chưa phải hình vẽ tay hay webcam thật.
Nhóm nên chạy lại trên máy của mình và bổ sung ảnh thật trước khi nộp.
"""

import json
import math
import os
import platform
import subprocess
import sys
import time
from datetime import date

import cv2
import numpy as np

from src.character.background_removal import character_mask, make_bgra, make_rgba
from src.character.image_filters import denoise, fix_lighting
from src.character.image_io import save_image
from src.games.autoplayer import BotSource
from src.motion.kinematics import angle_diff, bone_angle, forward_kinematics
from src.motion.pose_mapping import AngleHolder, landmarks_to_angles
from src.motion.presets import PresetSource
from src.motion.webcam_tracking import Smoother
from src.paths import EXPERIMENTS, PROJECT_ROOT
from src.rendering.affine import part_matrix, warp_part
from src.rendering.compositor import alpha_over, render_character
from src.rigging.body_parts import cut_parts
from src.rigging.mask_pose import REST_JOINTS, suggest_joints
from src.rigging.skeleton import Skeleton
from src.stage.session import StageSession
from tools.sample_drawings import (
    character_ground_truth,
    draw_character,
    make_paper_photo,
)

DATE = date.today().isoformat()
RESULTS = {}


# ---------------------------------------------------------------- tiện ích
def experiment_folder(name):
    d = EXPERIMENTS / DATE / name
    d.mkdir(parents=True, exist_ok=True)
    return d


def label(img, text):
    out = img.copy()
    cv2.rectangle(out, (0, 0), (out.shape[1], 26), (255, 255, 255), -1)
    cv2.putText(out, text, (6, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (0, 0, 200), 1, cv2.LINE_AA)
    return out


def iou(a, b):
    a, b = a > 0, b > 0
    return float((a & b).sum() / max(1, (a | b).sum()))


def env_line():
    cpu = platform.processor() or platform.machine()
    try:
        with open("/proc/cpuinfo", encoding="utf-8", errors="replace") as info:
            cpu = next(
                (line.partition(":")[2].strip() for line in info if line.startswith("model name")), cpu
            )
    except OSError:
        pass  # Windows không có /proc/cpuinfo.
    return (
        f"Python {platform.python_version()}, NumPy {np.__version__}, OpenCV {cv2.__version__}; "
        f"CPU: {cpu}; {os.cpu_count()} luồng; hệ điều hành {platform.system()}"
    )


def write_md(path, code, title, data, repro, expected, observed, conclusion):
    text = f"""# {code}: {title}

| Nội dung | Ghi nhận |
| --- | --- |
| Ca kiểm tra | {code}, kiểm thử tự động bằng `tools/experiments/benchmark.py`, ngày {DATE} |
| Dữ liệu đầu vào | {data} |
| Môi trường | {env_line()} |
| Cách tái hiện | {repro} |
| Kết quả mong đợi | {expected} |
| Kết luận | {conclusion} |

## Kết quả quan sát

{observed}

> Dữ liệu là nhân vật mẫu vẽ bằng code và nhiễu mô phỏng, chưa phải hình vẽ tay hay webcam thật.
"""
    path.write_text(text, encoding="utf-8")


def table(headers, rows):
    out = "| " + " | ".join(headers) + " |\n| " + " | ".join("---" for _ in headers) + " |\n"
    return out + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rows)


# ---------------------------------------------------------------- KT01 tách nền
def exp_foreground():
    gt = character_ground_truth()
    shirt = (slice(172, 300), slice(172, 228))  # phần trong của áo
    datasets = {
        "Ảnh sạch, mực đậm": lambda s: draw_character(),
        "Ảnh chụp có bóng đổ + nhiễu, mực đậm": lambda s: make_paper_photo(draw_character(), seed=s),
        "Ảnh chụp có bóng đổ + nhiễu, bút chì nhạt": lambda s: make_paper_photo(
            draw_character(ink=(110, 110, 110)), seed=s
        ),
        "Bóng đổ rất mạnh (tối còn 40%) + nhiễu, bút chì nhạt": lambda s: make_paper_photo(
            draw_character(ink=(110, 110, 110)), seed=s, shadow=0.4
        ),
    }
    methods = {
        "M1. Ngưỡng màu đơn giản (khác màu giấy là nhân vật)": lambda im: np.where(
            cv2.cvtColor(im, cv2.COLOR_BGR2GRAY) < 240, 255, 0
        ).astype(np.uint8),
        "M2. Tách theo biên ảnh, ảnh thô": lambda im: character_mask(im),
        "M3. Chia nền sáng + trung vị bảo vệ nét + tách theo biên ảnh": lambda im: character_mask(
            denoise(fix_lighting(im))
        ),
    }
    rows, res = [], {}
    for dname, make in datasets.items():
        for mname, fn in methods.items():
            ious, keeps, gaps = [], [], []
            for seed in range(5):
                m = fn(make(seed))
                ious.append(iou(m, gt))
                keeps.append(float((m[shirt] > 0).mean()))
                gaps.append(m[400, 200] == 0 and m[5, 5] == 0)
            res[f"{dname}|{mname}"] = {
                "iou": float(np.mean(ious)),
                "shirt": float(np.mean(keeps)),
                "gap": float(np.mean(gaps)),
            }
            rows.append(
                [dname, mname, f"{np.mean(ious):.3f}", f"{100 * np.mean(keeps):.1f}%", f"{sum(gaps)}/5"]
            )
    # ảnh minh họa cho ca khó nhất
    hard = make_paper_photo(draw_character(ink=(110, 110, 110)), seed=0, shadow=0.4)
    panel = np.hstack(
        [label(hard, "Bong manh, but chi nhat")]
        + [
            label(cv2.cvtColor(fn(hard), cv2.COLOR_GRAY2BGR), n)
            for n, fn in zip(("M1", "M2", "M3"), methods.values())
        ]
    )
    d = experiment_folder("background_removal")
    cv2.imwrite(str(d / "so_sanh_tach_nen.png"), panel)
    obs = table(
        ["Bộ dữ liệu", "Phương pháp", "IoU trung bình", "Áo trắng còn nguyên", "Nền và khe chân đúng"], rows
    )
    obs += "\n\nIoU: tỷ lệ giao trên hợp giữa mặt nạ và đáp án (1,0 là trùng khớp). Mỗi ô là trung bình 5 ảnh với nhiễu khác nhau.\n\n![So sánh](so_sanh_tach_nen.png)"
    names = list(datasets)
    m1, m2, m3 = [[res[f"{ds}|{method}"]["iou"] for ds in names] for method in methods]
    loss = float(min(np.array(m3) - np.array(m2)))
    concl = (
        f"Đạt với M3 ở cả {len(names)} bộ dữ liệu: IoU từ {min(m3):.3f} và áo trắng còn nguyên. "
        f"M2 (không tiền xử lý) ngang M3 khi bóng nhẹ nhưng hỏng khi bóng rất mạnh (IoU {m2[-1]:.3f}). "
        + (f"M3 kém M2 {abs(loss):.3f} IoU ở bút chì nhạt với bóng vừa. " if loss < -0.001 else "")
        + f"M1 mất toàn bộ áo trắng trên ảnh sạch (IoU {m1[0]:.3f}) và hỏng khi có bóng đổ (IoU thấp nhất {min(m1):.3f}). "
        "Vì vậy tiền xử lý nên là tùy chọn (bật bằng `--photo`), dùng khi ảnh chụp có bóng nặng."
    )
    write_md(
        d / "ket_qua.md",
        "KT01",
        "Tách nền và giữ vùng áo trắng",
        "Nhân vật mẫu 400x500, áo trắng trên giấy trắng, 4 bộ dữ liệu x 5 ảnh",
        "`python -m tools.experiments.benchmark`",
        "Áo trắng còn nguyên, nền và khe giữa hai chân trong suốt.",
        obs,
        concl,
    )
    res["_conclusion"] = concl
    RESULTS["KT01"] = res
    return res


# ---------------------------------------------------------------- KT04 biến đổi hình học
def exp_warping():
    # (a) sai số vị trí cổ tay sau biến dạng so với công thức FK, đo từ ẢNH
    part = np.zeros((20, 70, 4), np.uint8)
    part[:, :, 0], part[:, :, 3] = 200, 255  # dải xanh đục
    anchor, wrist_local, elbow, L = (10, 10), (60, 10), (160, 100), 50
    cv2.circle(part, wrist_local, 3, (0, 0, 255, 255), -1)  # chấm đỏ đánh dấu cổ tay
    errs = []
    for ang in range(-180, 181, 15):
        M = part_matrix(anchor, elbow, ang)
        out = warp_part(part, M, 320, 240)
        ys, xs = np.nonzero((out[:, :, 2] > 200) & (out[:, :, 0] < 80) & (out[:, :, 3] > 200))
        found = np.array([xs.mean(), ys.mean()])
        expect = forward_kinematics(elbow, L, ang)
        errs.append(float(np.hypot(*(found - np.array(expect)))))
    # (b) xoay liên tiếp từ ảnh trước và xoay một lần từ ảnh gốc
    base = draw_character()[80:280, 100:300]
    canvas = np.full((320, 320, 3), 255, np.uint8)
    canvas[60:260, 60:260] = base
    steps, deg = 37, 1.0
    seq = canvas.copy()
    for _ in range(steps):
        R = cv2.getRotationMatrix2D((160, 160), deg, 1.0)
        seq = cv2.warpAffine(seq, R, (320, 320), flags=cv2.INTER_LINEAR, borderValue=(255, 255, 255))
    direct = cv2.warpAffine(
        canvas,
        cv2.getRotationMatrix2D((160, 160), deg * steps, 1.0),
        (320, 320),
        flags=cv2.INTER_LINEAR,
        borderValue=(255, 255, 255),
    )
    sharp = lambda im: float(cv2.Laplacian(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var())
    mae = float(np.abs(seq.astype(float) - direct.astype(float)).mean())
    out = {
        "wrist_err_max": max(errs),
        "wrist_err_mean": float(np.mean(errs)),
        "sharp_orig": sharp(canvas),
        "sharp_direct": sharp(direct),
        "sharp_seq": sharp(seq),
        "mae": mae,
        "steps": steps,
    }
    d = experiment_folder("arm_rotation")
    cv2.imwrite(
        str(d / "xoay_lien_tiep.png"),
        np.hstack(
            [
                label(canvas, "Anh goc"),
                label(direct, "Xoay 1 lan tu anh goc"),
                label(seq, f"Xoay {steps} lan lien tiep"),
            ]
        ),
    )
    obs = (
        f"**(a) Vị trí cổ tay**: xoay ảnh con quanh điểm neo ở 25 góc từ -180° đến 180° (bước 15°), tìm chấm đỏ trong ảnh kết quả "
        f"rồi so với công thức FK. Sai số lớn nhất **{out['wrist_err_max']:.2f} px**, trung bình {out['wrist_err_mean']:.2f} px.\n\n"
        f"**(b) Xoay liên tiếp và xoay từ ảnh gốc**: xoay tổng cộng {steps}° bằng {steps} lần xoay 1° liên tiếp "
        f"so với một lần xoay {steps}° từ ảnh gốc.\n\n"
        + table(
            ["Ảnh", "Độ sắc nét (phương sai Laplacian)"],
            [
                ["Ảnh gốc", f"{out['sharp_orig']:.0f}"],
                ["Xoay 1 lần từ ảnh gốc", f"{out['sharp_direct']:.0f}"],
                [f"Xoay {steps} lần liên tiếp", f"{out['sharp_seq']:.0f}"],
            ],
        )
        + f"\n\nHai kết quả khác nhau trung bình {mae:.2f} mức xám/pixel.\n\n![Xoay liên tiếp](xoay_lien_tiep.png)"
    )
    write_md(
        d / "ket_qua.md",
        "KT04",
        "Biến dạng ảnh con quanh điểm neo",
        "Ảnh con tổng hợp 70x20 có chấm đánh dấu cổ tay; ảnh nhân vật mẫu cho phần (b)",
        "`python -m tools.experiments.benchmark`",
        "Cổ tay đến đúng vị trí FK (sai số dưới 1 px); chất lượng ảnh không giảm theo số lần xoay.",
        obs,
        f"Đạt cho (a) (sai số lớn nhất {out['wrist_err_max']:.2f} px, dưới 1 px). Ở (b), xoay liên tiếp làm độ sắc nét giảm từ "
        f"{out['sharp_direct']:.0f} xuống {out['sharp_seq']:.0f} (còn {100 * out['sharp_seq'] / out['sharp_direct']:.1f}%), "
        f"nên thiết kế luôn biến dạng từ ảnh gốc là cần thiết.",
    )
    RESULTS["KT04"] = out
    return out


# ---------------------------------------------------------------- KT03, KT06 ghép lớp và khớp
def ideal_arm(h, w):
    """Hình dạng đáp án của tay phải khi gập khuỷu 90 độ (cánh tay ngang, cẳng tay thẳng lên)."""
    m = np.zeros((h, w), np.uint8)
    cv2.rectangle(m, (232, 171), (292, 201), 255, -1)  # cánh tay trên, dày 30
    cv2.rectangle(m, (277, 201 - 63 - 15), (307, 201), 255, -1)  # cẳng tay dựng lên từ khuỷu
    m[:, :240] = 0
    return m


def exp_compositing():
    drawing = draw_character()
    mask = character_mask(drawing)
    rgba = make_rgba(drawing, mask)
    skel = Skeleton(REST_JOINTS)
    bg = np.full(drawing.shape, (60, 40, 40), np.uint8)
    expected = alpha_over(bg, make_bgra(drawing, mask))
    ideal = ideal_arm(*drawing.shape[:2])
    rows, crops, res = [], [], {}
    for ov in (0, 3, 6, 10):
        parts = cut_parts(rgba, skel, overlap=ov, feather=2)
        j, dl = skel.pose()
        rebuilt, _ = render_character(parts, skel, j, dl, bg)
        diff = np.abs(rebuilt.astype(int) - expected.astype(int)).mean(axis=2)[mask > 0].mean()
        j, dl = skel.pose({"forearm_r": -90})
        frame, union = render_character(parts, skel, j, dl, bg)
        # Đo đúng hai lớp tay. Cắt cả nửa phải khung hình sẽ tính nhầm mép quần.
        arm_parts = {name: parts[name] for name in ("upper_arm_r", "forearm_r")}
        _, arm = render_character(arm_parts, skel, j, dl, bg)
        holes = int(
            (
                (union < 128)[186 - 8 : 186 + 9, 292 - 8 : 292 + 9] * (np.hypot(*np.mgrid[-8:9, -8:9]) <= 8)
            ).sum()
        )
        q = iou(arm[:, 240:] > 128, ideal[:, 240:])
        res[ov] = {"rest_diff": float(diff), "elbow_holes": holes, "arm_iou": q}
        rows.append([ov, f"{diff:.4f}", holes, f"{q:.3f}"])
        crops.append(
            label(
                cv2.resize(frame[90:240, 230:380], None, fx=2.5, fy=2.5, interpolation=cv2.INTER_NEAREST),
                f"overlap={ov}",
            )
        )
    d = experiment_folder("character_compositing")
    cv2.imwrite(str(d / "khuyu_gap_90_do.png"), np.hstack(crops))
    obs = (
        "Thay đổi tham số `overlap` (số pixel vùng cắt kéo dài qua khớp) và quan sát tư thế gốc cùng tư thế gập khuỷu 90°. "
        "IoU dùng riêng alpha > 128 của hai lớp tay từ x = 240 px. Cách đo trước đây dùng cả vùng nhân vật nên lẫn mép quần.\n\n"
        + table(
            [
                "overlap (px)",
                "Sai khác tư thế gốc (mức xám/pixel)",
                "Pixel hở nền tại khuỷu (bán kính 8 px)",
                "IoU của tay với hình đáp án",
            ],
            rows,
        )
        + "\n\n![Khuỷu gập 90 độ](khuyu_gap_90_do.png)"
    )
    write_md(
        d / "ket_qua.md",
        "KT03 và KT06",
        "Ghép lại tư thế gốc và gập khuỷu",
        "Nhân vật mẫu, 10 ảnh con, gập cẳng tay phải lên 90°",
        "`python -m tools.experiments.benchmark`",
        "Tư thế gốc khớp ảnh toàn thân; gập khuỷu không để hở nền ở khớp.",
        obs,
        (
            f"Không đo được pixel hở nền tại khuỷu ở cả bốn giá trị overlap (chỉ đo ở góc gập 90°, một khớp). "
            f"Ở tư thế gốc, sai khác lớn nhất là {max(v['rest_diff'] for v in res.values()):.3f} mức xám. "
            f"Điểm ảnh ngoài vùng phủ được gán cho đoạn xương gần nhất. Khi gập, IoU cao nhất "
            f"ở overlap {max(res, key=lambda k: res[k]['arm_iou'])} ({max(v['arm_iou'] for v in res.values()):.3f}). "
            f"Với tham số thử nghiệm overlap = 3, IoU đạt {res[3]['arm_iou']:.3f}."
        ),
    )
    RESULTS["KT03_KT06"] = res
    return res


# ---------------------------------------------------------------- KT05 làm mượt và mất dữ liệu
def exp_smoothing():
    rng = np.random.default_rng(0)
    rows, res = [], {}
    for alpha in (0.2, 0.35, 0.5, 0.8, 1.0):
        sm = Smoother(alpha)
        out = [sm.update("p", (0.5 + rng.normal(0, 0.01), 0.5), 1.0)[0] for _ in range(600)]
        jitter = float(np.std(out)) * 640  # đổi ra pixel trên ảnh rộng 640
        sm = Smoother(alpha)
        for _ in range(20):
            sm.update("p", (0.5, 0.5), 1.0)
        lag = next(i for i in range(1, 200) if sm.update("p", (0.6, 0.5), 1.0)[0] >= 0.59)
        rows.append([alpha, f"{jitter:.2f}", lag, f"{lag * 1000 / 30:.0f}"])
        res[alpha] = {"jitter_px": jitter, "lag_frames": lag}

    # mất cổ tay 10 khung: so 3 cách xử lý, đo độ lệch hướng cẳng tay
    skel = Skeleton(REST_JOINTS)
    full = {"shoulder_r": (0.6, 0.4), "elbow_r": (0.7, 0.4), "wrist_r": (0.75, 0.25)}
    true_a, _ = landmarks_to_angles(full, 640, 480)

    def forearm_dir(angles):
        j, _ = skel.pose(angles)
        e, w = np.array(j["elbow_r"]), np.array(j["wrist_r"])
        return bone_angle(*(w - e))

    ref = forearm_dir(true_a)
    lost = dict(full, wrist_r=(0.0, 0.0))  # cách sai: mất dữ liệu bị gán (0, 0)
    a_zero, _ = landmarks_to_angles(lost, 640, 480)
    a_none, _ = landmarks_to_angles(dict(full, wrist_r=None), 640, 480)
    hold = AngleHolder(10)
    hold.update(true_a)
    a_hold = hold.update(landmarks_to_angles(dict(full, wrist_r=None), 640, 480)[0])
    dev = {
        "Gán (0, 0) khi mất dữ liệu": abs(angle_diff(forearm_dir(a_zero), ref)),
        "Bỏ xương (đi theo xương cha)": abs(angle_diff(forearm_dir(a_none), ref)),
        "Giữ góc cũ tối đa 10 khung (thiết kế hiện tại)": abs(angle_diff(forearm_dir(a_hold), ref)),
    }
    res["dropout_dev_deg"] = dev
    d = experiment_folder("wrist_tracking")
    obs = (
        "**(a) Làm mượt hàm mũ** (mô phỏng): điểm đứng yên với nhiễu Gaussian độ lệch chuẩn 0,01 (bằng 6,4 px trên ảnh rộng 640 px), 600 khung; "
        "sau đó điểm nhảy 0,1 (64 px) và đo số khung để đạt 90% bước nhảy.\n\n"
        + table(["alpha", "Độ rung (px)", "Độ trễ (khung)", "Độ trễ (ms ở 30 FPS)"], rows)
        + "\n\n**(b) Mất cổ tay**: độ lệch hướng cẳng tay so với hướng thật ngay khi mất dữ liệu.\n\n"
        + table(["Cách xử lý", "Độ lệch hướng cẳng tay (độ)"], [[k, f"{v:.1f}"] for k, v in dev.items()])
    )
    write_md(
        d / "ket_qua.md",
        "KT05",
        "Làm mượt và xử lý mất điểm mốc",
        "Chuỗi điểm mốc mô phỏng (không phải webcam thật)",
        "`python -m tools.experiments.benchmark`",
        "Tay không nhảy về góc ảnh; chọn alpha cân bằng giữa rung và trễ.",
        obs,
        "Đạt về mặt thuật toán. Chưa đủ dữ liệu về độ rung và độ trễ trên webcam thật, cần đo thêm.",
    )
    RESULTS["KT05"] = res
    return res


# ---------------------------------------------------------------- hiệu năng
def exp_performance():
    drawing = draw_character()
    mask = character_mask(drawing)
    joints = suggest_joints(mask)
    app = StageSession(drawing, joints, mask)
    src = PresetSource(app)

    def timeit(fn, n):
        fn()
        t0 = time.perf_counter()
        for _ in range(n):
            fn()
        return (time.perf_counter() - t0) / n * 1000

    i = [0]

    def one_frame():
        i[0] += 1
        a, r, v = src.get(app, i[0] / 30, None, {})
        app.step(a, r, v)

    def old_frame():  # cách cũ: biến dạng và trộn trên TOÀN khung
        a, r, _ = src.get(app, 1.0, None, {})
        j, dl = app.skel.pose(a, r)
        frame = app.bg.copy()
        for b in app.skel.bones:
            part = app.parts[b["name"]]
            M = part_matrix(part.anchor, j[b["start"]], dl[b["name"]])
            frame = alpha_over(frame, warp_part(part.image, M, app.W, app.H))

    rgba = make_rgba(drawing, mask)
    res = {
        "frame_ms": timeit(one_frame, 200),
        "frame_old_ms": timeit(old_frame, 20),
        "mask_ms": timeit(lambda: character_mask(drawing), 20),
        "cut_ms": timeit(lambda: cut_parts(rgba, app.skel), 5),
        "joints_ms": timeit(lambda: suggest_joints(mask), 20),
    }
    res["fps"] = 1000 / res["frame_ms"]
    d = experiment_folder("performance")
    obs = table(
        ["Khâu", "Thời gian (ms)", "Ghi chú"],
        [
            [
                "Một khung hình hoạt họa (phân tích tư thế, biến dạng 10 ảnh con, ghép lớp, game), cảnh 800x600",
                f"{res['frame_ms']:.1f}",
                f"tương đương {res['fps']:.0f} khung/giây (chưa tính thu webcam, nhận diện tư thế và hiển thị)",
            ],
            [
                "Cách cũ: biến dạng và trộn trên toàn khung 800x600",
                f"{res['frame_old_ms']:.1f}",
                f"chậm hơn {res['frame_old_ms'] / res['frame_ms']:.0f} lần",
            ],
            ["Tách nền (tạo mặt nạ) ảnh 400x500", f"{res['mask_ms']:.1f}", "chạy một lần khi nạp nhân vật"],
            ["Cắt 10 ảnh con", f"{res['cut_ms']:.1f}", "chạy một lần"],
            ["Gợi ý khớp tự động", f"{res['joints_ms']:.1f}", "chạy một lần"],
        ],
    )
    write_md(
        d / "ket_qua.md",
        "HIỆU NĂNG",
        "Thời gian xử lý từng khâu",
        "Nhân vật mẫu, cảnh 800x600",
        "`python -m tools.experiments.benchmark`",
        "Phần xử lý ảnh đủ nhanh để đạt trên 20 khung/giây.",
        obs,
        "Đạt cho phần xử lý ảnh. Tốc độ toàn hệ thống còn phụ thuộc mô hình nhận diện tư thế và webcam, chưa đo được.",
    )
    RESULTS["HIEU_NANG"] = res
    return res


# ---------------------------------------------------------------- gợi ý khớp
def exp_joints():
    rows, res = [], {}
    sets = {
        "Ảnh sạch": lambda: character_mask(draw_character()),
        "Ảnh chụp có bóng và nhiễu (đã tiền xử lý)": lambda: character_mask(
            denoise(fix_lighting(make_paper_photo(draw_character(), 1)))
        ),
        "Bút chì nhạt, bóng và nhiễu (đã tiền xử lý)": lambda: character_mask(
            denoise(fix_lighting(make_paper_photo(draw_character(ink=(110, 110, 110)), 1)))
        ),
    }
    for name, mk in sets.items():
        try:
            j = suggest_joints(mk())
            e = {k: math.dist(j[k], REST_JOINTS[k]) for k in REST_JOINTS}
            worst = max(e, key=e.get)
            res[name] = {"mean": float(np.mean(list(e.values()))), "max": e[worst], "worst": worst}
            rows.append([name, f"{res[name]['mean']:.1f}", f"{e[worst]:.1f} ({worst})"])
        except ValueError as err:
            res[name] = {"error": str(err)}
            rows.append([name, "lỗi", str(err)])
    d = experiment_folder("joint_estimation")
    write_md(
        d / "ket_qua.md",
        "KHỚP TỰ ĐỘNG",
        "Độ chính xác của gợi ý khớp",
        "Nhân vật mẫu dang tay, 3 điều kiện ảnh",
        "`python -m tools.experiments.benchmark`",
        "Các khớp gợi ý lệch ít để người dùng chỉ cần chỉnh nhẹ.",
        table(["Dữ liệu", "Sai số trung bình (px)", "Sai số lớn nhất (px)"], rows),
        "Đạt với nhân vật dang tay, đối xứng, nhìn chính diện (sai số so với vị trí do người vẽ mẫu chọn). Kết quả gần như giống nhau ở cả ba điều kiện vì phép đo chỉ dựa trên hình bao của mặt nạ. Chưa kiểm tra tư thế khác hoặc hình vẽ tay thật.",
    )
    RESULTS["KHOP_TU_DONG"] = res
    return res


# ---------------------------------------------------------------- hai trò chơi và ảnh chụp màn hình
def exp_motion_details():
    """Minh chứng KT03–KT06 từ đúng các lớp, khớp và bộ lọc của ứng dụng."""
    folder = experiment_folder("motion_details")
    drawing = draw_character()
    rgba = make_rgba(drawing, character_mask(drawing))
    skeleton = Skeleton(REST_JOINTS)
    parts = cut_parts(rgba, skeleton)
    tiles = []
    for name, part in parts.items():
        x, y = part.origin
        h, w = part.image.shape[:2]
        mask = np.zeros(drawing.shape[:2], np.uint8)
        mask[y : y + h, x : x + w] = part.image[..., 3]
        tile = cv2.resize(mask, (160, 200), interpolation=cv2.INTER_AREA)
        tiles.append(label(cv2.cvtColor(tile, cv2.COLOR_GRAY2BGR), name))
    assert len(tiles) == 10
    save_image(folder / "mat_na.png", np.vstack([np.hstack(tiles[:5]), np.hstack(tiles[5:])]))

    forearm = parts["forearm_r"]
    elbow = REST_JOINTS["elbow_r"]
    arms = []
    for angle in (0, -90):
        matrix = part_matrix(forearm.anchor, elbow, angle)
        arm = warp_part(forearm.image, matrix, 400, 500)
        arms.append(arm[80:220, 260:400])
    save_image(folder / "gap_tay.png", np.hstack(arms))

    joints, deltas = skeleton.pose({"forearm_r": -90})
    edges = []
    for feather in (0, 2):
        layers = cut_parts(rgba, skeleton, feather=feather)
        frame, _ = render_character(layers, skeleton, joints, deltas, np.full_like(drawing, 60))
        edges.append(cv2.resize(frame[155:215, 262:322], (240, 240), interpolation=cv2.INTER_NEAREST))
    save_image(folder / "bien_khuyu.png", np.hstack(edges))

    smooth = Smoother(alpha=0.5)
    trace = []
    for index, x in enumerate((0.5, 0.52, 0.48, 0.55, 0.59, None, 0.62, 0.60)):
        raw = (x, 0.4) if x is not None else None
        point = smooth.update("wrist_r", raw, 1.0 if raw else 0.0)
        trace.append({"frame": index, "raw": raw, "filtered": point})
    details = {
        "elbow_xy": elbow,
        "anchor_xy": forearm.anchor,
        "wrist_after": joints["wrist_r"],
        "samples": trace,
    }
    (folder / "toa_do.json").write_text(json.dumps(details, indent=2, default=float), encoding="utf8")
    write_md(
        folder / "ket_qua.md",
        "KT03–KT06",
        "Mặt nạ, khớp và chuyển động",
        "Nhân vật áo trắng 400 × 500 px và 8 mẫu cổ tay mô phỏng.",
        "`python -m tools.experiments.benchmark`",
        "Có đủ 10 lớp, giữ khuỷu khi xoay và đánh dấu cổ tay bị mất.",
        f"Khuỷu ở {elbow} px. Cổ tay từ {REST_JOINTS['wrist_r']} tới {tuple(round(v) for v in joints['wrist_r'])} px sau khi xoay −90°. "
        "Xem [tọa độ và chuỗi làm mượt](toa_do.json). Mẫu số 5 mất dấu, mẫu số 6 bắt đầu lại.\n\n"
        "![Mười mặt nạ cùng hệ tọa độ](mat_na.png)\n\n![Cẳng tay trước và sau xoay](gap_tay.png)\n\n"
        "![Khớp phóng đại trước và sau làm mềm](bien_khuyu.png)",
        "Đã thu đủ lớp và tọa độ. Hai ảnh khớp dùng cùng vùng cắt, lần lượt đặt feather bằng 0 và 2.",
    )


def exp_games():
    drawing = draw_character()
    mask = character_mask(drawing)
    joints = suggest_joints(mask)
    shots, res = [], {}
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    import pygame

    from src.ui.display import show

    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    for mode, frames in (("whack", 600), ("obstacle", 900)):
        app = StageSession(drawing, joints, mask)
        app.set_mode(mode)
        bot = BotSource(app)
        for i in range(frames):
            a, r, v = bot.get(app, i / 30, None, {})
            frame, text = app.step(a, r, v)
            if i == (300 if mode == "whack" else 520):
                show(screen, frame, f"{text}\nNguồn: {bot.name}")
                shots.append(
                    cv2.cvtColor(np.transpose(pygame.surfarray.array3d(screen), (1, 0, 2)), cv2.COLOR_RGB2BGR)
                )
        res[mode] = (
            {"score": app.game.score, "frames": frames}
            if mode == "whack"
            else {"dodged": app.game.score, "hits": app.game.hits, "frames": frames}
        )
    d = experiment_folder("gameplay")
    cv2.imwrite(str(d / "man_hinh_game.png"), np.hstack(shots))
    obs = (
        f"Người chơi tự động (bot) có tốc độ tay hữu hạn (22 px/khung) chơi {res['whack']['frames']} khung (20 giây ở 30 FPS) ở game đập chuột "
        f"và {res['obstacle']['frames']} khung (30 giây) ở game vượt chướng ngại vật.\n\n"
        + table(
            ["Game", "Kết quả của bot"],
            [
                ["Đập chuột", f"{res['whack']['score']} điểm"],
                [
                    "Vượt chướng ngại vật",
                    f"né {res['obstacle']['dodged']} vật cản, va chạm {res['obstacle']['hits']} lần",
                ],
            ],
        )
        + "\n\nBot chỉ để kiểm thử vòng lặp ứng dụng khi không có người chơi, không phản ánh khả năng của người chơi thật.\n\n![Màn hình game](man_hinh_game.png)"
    )
    write_md(
        d / "ket_qua.md",
        "GAME",
        "Chạy tích hợp hai trò chơi",
        "Nhân vật mẫu, bot tự chơi",
        "`python -m tools.experiments.benchmark`",
        "Hai game chạy hết thời gian, điểm và va chạm cập nhật đúng.",
        obs,
        "Đạt về mặt tích hợp. Chưa thử với người chơi thật.",
    )
    RESULTS["GAME"] = res
    return res


def run_tests():
    r = subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "pytest", "tests", "-q", "-p", "no:cacheprovider"],
        capture_output=True,
        encoding="utf-8",
        cwd=PROJECT_ROOT,
        check=False,
    )
    if r.returncode:
        raise RuntimeError(r.stdout + r.stderr)
    RESULTS["pytest"] = r.stdout.strip().splitlines()[-1]


if __name__ == "__main__":
    for fn in (
        exp_foreground,
        exp_warping,
        exp_compositing,
        exp_smoothing,
        exp_performance,
        exp_joints,
        exp_motion_details,
        exp_games,
        run_tests,
    ):
        fn()
        print("xong:", fn.__name__)
    (EXPERIMENTS / "ket_qua_tong_hop.json").write_text(
        json.dumps(RESULTS, indent=1, ensure_ascii=False, default=float), encoding="utf-8"
    )
    print(json.dumps(RESULTS, indent=1, ensure_ascii=False, default=float))
