"""Tải riêng Stable Zero123 cho chức năng tạo góc nhìn 2D. Không chạy mã từ kho mô hình."""

from pathlib import Path

from tools.model_download import download as download_file
from tools.model_download import valid

REVISION = "a6c09344fbd45843d35f2095c203c4a8e55b4dbb"
BASE_URL = (
    f"https://huggingface.co/ashawkey/stable-zero123-diffusers/resolve/{REVISION}/"
)
FOLDER = Path(__file__).resolve().parents[1] / "assets" / "models" / "stable-zero123"
FILES = {
    "scheduler/scheduler_config.json": "9782a5499941b1ff69e099ea63475847f6557f0862511886442fdc130b66f907",
    "image_encoder/config.json": "b6d6ec1ba9d811127f539520ac6dc61e18124b3b2f128b4d6d7f2552084372a4",
    "unet/config.json": "63d8a06076480c69822e6dd6074f38127949fc092d5704df5b0a69de2e1f26a8",
    "vae/config.json": "1eddf6625bc1f6eee90472ec78dc78481273d7be3e8874b49c621792d2a8114d",
    "clip_camera_projection/diffusion_pytorch_model.safetensors": "0cb292c6da02a0d8866c4378cd6053e097c7a6bdf0886cc4ac1fba2bda3af6f0",
    "image_encoder/model.safetensors": "0dd0c1777bb75e2e9b7aa29b799b3ee8ebaaaa731e2c471a9ec589f12542cce7",
    "vae/diffusion_pytorch_model.safetensors": "3e4c08995484ee61270175e9e7a072b66a6e4eeb5f0c266667fe1f45b90daf9a",
    "unet/diffusion_pytorch_model.safetensors": "df42cdcac55d5b89c15a0512845db20a6213f1eaa129f201dfc080fc8642d220",
}


def download(name, digest):
    download_file(BASE_URL + name, FOLDER / name, digest)


def verify(folder=FOLDER):
    for name, digest in FILES.items():
        if not valid(folder / name, digest):
            raise ValueError(f"Thiếu hoặc sai trọng số {name}. Chạy lại CaiDatVaChay.bat.")


if __name__ == "__main__":
    for name, digest in FILES.items():
        print(name, flush=True)
        download(name, digest)
    print("OK", FOLDER)
