"""Lấy đúng trọng số FOMM TaiChi rồi chỉ giữ bộ sinh dùng để dựng nhân vật."""

import argparse
import hashlib
import tempfile
from pathlib import Path

from tools.model_download import download, valid

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "assets/models/fomm-taichi-2d.safetensors"
URL = (
    "https://huggingface.co/gqy2468/first-order-model/resolve/"
    "f1a49e723f7041f26a16274ed2c633966ebd49b5/taichi-cpk.pth.tar"
)
SHA256 = "904a325dacf48ee857efd7898d6fa950f7e99ea5fd203964f84b3f555ecabbf0"
GENERATOR_SHA256 = "7c7cb08de90577092ffaae3642d9bb384d7f9be1d706a2f3ee41766a15d6b803"


def convert(source, target):
    import torch
    from safetensors.torch import save_file

    with source.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA256:
            raise ValueError("Trọng số TaiChi không đúng phiên bản.")
    state = torch.load(source, map_location="cpu", weights_only=True)["generator"]
    # Dùng trường chuyển động từ khung xương. Không cần bộ dò 10 điểm,
    # bộ ước lượng chuyển động, bộ phân biệt hoặc dữ liệu huấn luyện.
    weights = {
        key: value.half().contiguous()
        for key, value in state.items()
        if not key.startswith("dense_motion_network.")
        and not key.endswith("num_batches_tracked")
    }
    save_file(weights, str(target))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, help="Tệp taichi-cpk.pth.tar đã tải")
    args = parser.parse_args()
    if args.source is None and valid(MODEL, GENERATOR_SHA256):
        print("Đã có", MODEL.name)
        return
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    source = args.source
    if source is None:
        source = MODEL.parent / ".fomm-taichi.download"
        download(URL, source, SHA256)
    with tempfile.TemporaryDirectory(dir=MODEL.parent) as tmp:
        result = Path(tmp) / MODEL.name
        convert(source, result)
        if not valid(result, GENERATOR_SHA256):
            raise ValueError("Bộ sinh FOMM sau chuyển đổi không đúng phiên bản.")
        result.replace(MODEL)
    if args.source is None:
        source.unlink()
    print("Đã lưu", MODEL)


if __name__ == "__main__":
    main()
