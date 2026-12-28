"""Cài hai môi trường của SketchMotion. Chạy bằng Python của .venv từ file BAT."""

import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VIEWS = ROOT / ".venv-views"
AI_PYTHON = VIEWS / "Scripts/python.exe"
TORCH = "2.8.0"


def torch_build():
    """Chọn gói cài trước khi có PyTorch. Khi chạy sẽ kiểm tra CUDA thực tế."""
    if os.environ.get("CUDA_VISIBLE_DEVICES") in ("", "-1"):
        return "cpu"
    try:
        result = subprocess.run(
            ["nvidia-smi.exe", "--query-gpu=compute_cap", "--format=csv,noheader"],
            capture_output=True, text=True, timeout=10, check=True,
        )
        capability = max(float(line) for line in result.stdout.splitlines())
    except (OSError, subprocess.SubprocessError, ValueError):
        return "cpu"
    if capability >= 10:
        return "cu128"
    return "cu126" if capability >= 5 else "cpu"


def install(python, *packages):
    subprocess.run(
        [python, "-I", "-X", "utf8", "-m", "pip", "--disable-pip-version-check",
         "install", "--timeout", "90", "--retries", "5", *packages],
        cwd=ROOT, check=True,
    )


def setup_views():
    if not AI_PYTHON.is_file():
        print("Đang tạo .venv-views...")
        subprocess.run([sys.executable, "-I", "-m", "venv", VIEWS], check=True)
    probe = "import sys; sys.exit(sys.version_info[:2] != (3, 12) or sys.maxsize < 2**32)"
    if subprocess.run([AI_PYTHON, "-I", "-c", probe]).returncode:
        sys.exit("Môi trường AI cũ bị lỗi. Đổi tên .venv-views rồi chạy lại tệp BAT.")
    build = torch_build()
    print(f"PyTorch {TORCH} ({build})")
    install(
        AI_PYTHON, f"torch=={TORCH}+{build}",
        "--index-url", f"https://download.pytorch.org/whl/{build}",
    )
    install(AI_PYTHON, "-r", "requirements-views.txt")
    print("Đang kiểm tra thư viện PyTorch và tạo góc nhìn...")
    subprocess.run(
        [AI_PYTHON, "-B", "-X", "utf8", "-m", "tools.torch_device"],
        cwd=ROOT,
        check=True,
    )


def main():
    if Path(sys.prefix).resolve() != (ROOT / ".venv").resolve():
        sys.exit("Hãy chạy CaiDatVaChay.bat để cài thư viện vào .venv của dự án.")
    print("[2/5] Kiểm tra thư viện ứng dụng (.venv)...")
    install(sys.executable, "-r", "requirements.txt")
    subprocess.run(
        [sys.executable, "-I", "-c",
         "import cv2, imageio_ffmpeg, mediapipe, numpy, onnx, onnxruntime, pygame"],
        check=True,
    )
    print("[3/5] Kiểm tra thư viện làm mượt và tạo góc nhìn (.venv-views)...")
    setup_views()
    print("[4/5] Kiểm tra và tải các mô hình còn thiếu...")
    for label, python, module in (
        ("1–7/9 Ảnh và tư thế", sys.executable, "tools.download_models"),
        ("8/9 FOMM TaiChi", AI_PYTHON, "tools.download_body"),
        ("9/9 Stable Zero123", sys.executable, "tools.download_views"),
    ):
        print(label)
        subprocess.run([python, "-B", "-u", "-m", module], cwd=ROOT, check=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Lỗi cài đặt: {error}")
