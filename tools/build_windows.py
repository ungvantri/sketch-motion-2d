"""Đóng gói bản Windows chạy ngoại tuyến, kèm hai mô hình đã kiểm tra."""

import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from src.model_files import read_model
from src.paths import ASSETS, OUTPUTS, PROJECT_ROOT, RTMPOSE_MODEL, WEBCAM_MODEL


def build(folder):
    args = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--onedir",
        "--name",
        "SketchMotion",
        "--hide-console",
        "hide-early",
        "--log-level",
        "WARN",
        "--noupx",
        "--distpath",
        str(folder / "dist"),
        "--workpath",
        str(folder / "work"),
        "--specpath",
        str(folder),
        "--icon",
        str(ASSETS / "ui/mark.png"),
        "--collect-binaries",
        "mediapipe",
        "--collect-binaries",
        "onnxruntime",
        "--exclude-module",
        "pytest",
    ]
    # Không đưa ảnh cá nhân, thư mục đầu ra hay tệp tải dở vào bản chạy.
    for name in ("backgrounds", "games", "characters", "ui", "motions"):
        args.extend(["--add-data", f"{ASSETS / name}:assets/{name}"])
    for path in (RTMPOSE_MODEL, WEBCAM_MODEL):
        read_model(path, path.name)
        args.extend(["--add-data", f"{path}:assets/models"])
    subprocess.run([*args, str(PROJECT_ROOT / "main.py")], check=True, cwd=PROJECT_ROOT)
    return folder / "dist" / "SketchMotion"


def check_release(app, folder):
    executable = app / "SketchMotion.exe"
    env = {**os.environ, "PYGAME_HIDE_SUPPORT_PROMPT": "1", "SDL_VIDEODRIVER": "dummy"}
    subprocess.run([executable, "--check-models"], cwd=folder, env=env, check=True, timeout=120)
    for mode in ("preview", "whack", "obstacle"):
        subprocess.run(
            [executable, "--sample", "--mode", mode, "--auto", "4", "--save", folder],
            cwd=folder,
            env=env,
            check=True,
            timeout=90,
        )
        if not (folder / f"{mode}_0003.png").is_file():
            raise RuntimeError(f"Chưa xuất đủ khung hình cho {mode}")


def main():
    if sys.platform != "win32":
        raise SystemExit("Cần chạy trên Windows.")
    release = OUTPUTS / "release"
    release.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(prefix="sketchmotion-", dir=release) as temp:
        folder = Path(temp)
        app = build(folder)
        check_release(app, folder)
        (app / "HUONG_DAN.txt").write_text(
            "Giải nén toàn bộ thư mục trước khi mở SketchMotion.exe.\n"
            "M để dùng mẫu, O để mở hình, P để mở ảnh chụp giấy.\n"
            "Enter để đi tiếp, Backspace để sửa, Home để về đầu. F1 xem phím tắt.\n"
            "Tab để đổi nguồn trên sân khấu. Chỉ chọn Webcam khi bạn muốn mở camera.\n"
            "B hoặc Thêm ảnh để chọn phông nền. Bạn cũng có thể thả ảnh vào sân khấu.\n"
            "Ctrl+S lưu vào outputs/characters. Nhấn L ở trang chủ để mở lại nhân vật.\n",
            encoding="utf-8-sig",
        )
        archive = shutil.make_archive(str(folder / "SketchMotion"), "zip", app.parent, app.name)
        target = release / "SketchMotion-Windows.zip"
        Path(archive).replace(target)
        print(target)


if __name__ == "__main__":
    main()
