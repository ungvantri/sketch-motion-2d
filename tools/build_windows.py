"""Đóng gói bản Windows chạy ngoại tuyến, kèm các mô hình đã kiểm tra."""

import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from src.model_files import read_model
from src.paths import (
    ASSETS,
    CLOTHING_MODEL,
    DETAIL_MODEL,
    OUTPUTS,
    PART_MODEL,
    PROJECT_ROOT,
    RTMPOSE_MODEL,
    SKIN_MODEL,
    SUBJECT_MODEL,
    WEBCAM_MODEL,
)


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
        "--collect-all",
        "imageio_ffmpeg",
        "--exclude-module",
        "pytest",
    ]
    # Không đưa ảnh cá nhân, thư mục đầu ra hay tệp tải dở vào bản chạy.
    for name in ("backgrounds", "games", "characters", "ui", "motions"):
        args.extend(["--add-data", f"{ASSETS / name}:assets/{name}"])
    args.extend(["--add-data", f"{ASSETS / 'LICENSE-BiRefNet.txt'}:assets"])
    args.extend(["--add-data", f"{ASSETS / 'LICENSE-BodyPix.txt'}:assets"])
    args.extend(["--add-data", f"{ASSETS / 'LICENSE-SCHP.txt'}:assets"])
    for path in (
        RTMPOSE_MODEL, SUBJECT_MODEL, WEBCAM_MODEL, DETAIL_MODEL, PART_MODEL, SKIN_MODEL,
        CLOTHING_MODEL,
    ):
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
    subprocess.run(
        [executable, "--sample", "--preset", "dance", "--auto", "15", "--video", folder / "test.mp4"],
        cwd=folder,
        env=env,
        check=True,
        timeout=90,
    )
    subprocess.run(
        [executable, "--sample", "--motion-video", app / "test-app/jumping-jacks.mp4",
         "--auto", "30", "--video", folder / "follow.mp4"],
        cwd=folder,
        env=env,
        check=True,
        timeout=90,
    )


def main():
    if sys.platform != "win32":
        raise SystemExit("Cần chạy trên Windows.")
    release = OUTPUTS / "release"
    release.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(prefix="sketchmotion-", dir=release) as temp:
        folder = Path(temp)
        app = build(folder)
        samples = app / "test-app"
        samples.mkdir()
        for name in ("jumping-jacks.mp4", "README.md"):
            shutil.copyfile(PROJECT_ROOT / "test-app" / name, samples / name)
        check_release(app, folder)
        (app / "HUONG_DAN.txt").write_text(
            "Giải nén toàn bộ thư mục trước khi mở SketchMotion.exe.\n"
            "M để dùng mẫu, O để mở hình, P để mở ảnh chụp giấy.\n"
            "Tại Khung xương, nhấn C để sửa đường cắt.\n"
            "Tô bằng chuột trái, trả về tự động bằng chuột phải. Enter áp dụng.\n"
            "Ảnh có phông phức tạp dùng BiRefNet. Nhấn T để tách chủ thể, N để lấy nét vẽ.\n"
            "Nhấn S ở bước Tách nền để lưu PNG trong suốt ở kích thước ảnh gốc.\n"
            "Enter để đi tiếp, Backspace để sửa, Home để về đầu. F1 xem phím tắt.\n"
            "Tab để đổi nguồn trên sân khấu. Chỉ chọn Webcam khi bạn muốn mở camera.\n"
            "Xem thử với Chuột giữ tư thế ảnh gốc. Kéo cổ tay rồi thả để giữ dáng.\n"
            "Nhấp chuột phải trên sân khấu để trả hai tay về tư thế gốc.\n"
            "O hoặc Mở video để nhân vật làm theo clip. Có thể thả tệp vào sân khấu.\n"
            "Clip mẫu và thông tin tác giả nằm trong test-app cạnh SketchMotion.exe.\n"
            "B hoặc Thêm ảnh để chọn phông nền. Bạn cũng có thể thả ảnh vào sân khấu.\n"
            "Tách nền bằng cọ hoặc Theo màu (C). Tab để xem ảnh gốc, Z để hoàn tác.\n"
            "M để chọn động tác, R để quay hoặc dừng và lưu MP4 vào outputs/videos.\n"
            "Ctrl+S lưu vào outputs/characters. Nhấn L ở trang chủ để mở lại nhân vật.\n",
            encoding="utf-8-sig",
        )
        archive = shutil.make_archive(str(folder / "SketchMotion"), "zip", app.parent, app.name)
        target = release / "SketchMotion-Windows.zip"
        Path(archive).replace(target)
        print(target)


if __name__ == "__main__":
    main()
