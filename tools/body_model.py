"""Bộ sinh FOMM TaiChi nhận ảnh gốc, bản dẫn tư thế và tọa độ tương ứng 2D.

Chạy riêng với PyTorch trong .venv-views. Giao tiếp qua hai luồng nhị phân
cục bộ, không lưu khung hình. Kiến trúc gốc của Aliaksandr Siarohin (MIT).
"""

import os
import sys

import numpy as np
import torch
from safetensors.torch import load_file
from torch.nn import functional as F

from tools.download_body import MODEL
from tools.torch_device import device

SIZE = 256
GRID = SIZE // 4


class PoseGenerator:
    def __init__(self):
        self.device = device()
        self.dtype = torch.float16 if self.device == "cuda" else torch.float32
        if self.device == "cpu":
            torch.set_num_threads(min(6, os.cpu_count() or 1))
        self.weights = load_file(str(MODEL), device=self.device)
        for name, value in self.weights.items():
            value = value.to(self.dtype)
            if value.ndim == 4:
                value = value.contiguous(memory_format=torch.channels_last)
            self.weights[name] = value

    def conv(self, x, name):
        kernel = self.weights[name + ".weight"]
        return F.conv2d(
            x, kernel, self.weights[name + ".bias"], padding=kernel.size(-1) // 2
        )

    def norm(self, x, name):
        params = ("running_mean", "running_var", "weight", "bias")
        return F.batch_norm(x, *(self.weights[name + "." + key] for key in params))

    def block(self, x, name):
        return F.relu(self.norm(self.conv(x, name + ".conv"), name + ".norm"))

    def encode(self, pixels):
        # Đầu vào BGR từ OpenCV. Bộ sinh nhận ảnh RGB trong [0, 1].
        x = torch.from_numpy(pixels).to(self.device, dtype=self.dtype)
        x = x.flip(-1).permute(2, 0, 1).unsqueeze(0) / 255
        x = self.block(x, "first")
        for i in range(2):
            x = F.avg_pool2d(self.block(x, f"down_blocks.{i}"), 2)
        return x

    def decode(self, x):
        for i in range(6):
            residual = x
            for j in (1, 2):
                name = f"bottleneck.r{i}"
                x = self.conv(
                    F.relu(self.norm(x, f"{name}.norm{j}")), f"{name}.conv{j}"
                )
            x = x + residual
        for i in range(2):
            x = self.block(F.interpolate(x, scale_factor=2), f"up_blocks.{i}")
        rgb = self.conv(x, "final").sigmoid()
        return (rgb[0].permute(1, 2, 0).flip(-1) * 255).round().byte().cpu().numpy()

    def synthesize(self, source, guide, coords):
        # Chuyển đặc trưng từ ảnh gốc sang tư thế đích. Ở vùng bị che,
        # mốc nằm ngoài ảnh và phần vải đổi hướng quá nhiều, lấy đặc trưng
        # của bản dẫn để mô hình không chép bàn tay hoặc mặt sai vị trí.
        grid = torch.from_numpy(coords).to(self.device).unsqueeze(0)
        mapped = F.grid_sample(source, grid[..., :2], align_corners=False)
        target = self.encode(guide)
        confidence = F.cosine_similarity(mapped, target.float(), dim=1, eps=1e-6)
        weight = ((confidence - 0.82) * 5.5).clamp(0, 1) * grid[..., 2]
        features = torch.lerp(target, mapped.to(self.dtype), weight[:, None].to(self.dtype))
        features = features.contiguous(memory_format=torch.channels_last)
        return self.decode(features)


def read_image():
    data = sys.stdin.buffer.read(SIZE * SIZE * 3)
    if not data:
        return None
    return np.frombuffer(bytearray(data), dtype=np.uint8).reshape(SIZE, SIZE, 3)


@torch.inference_mode()
def main():
    initial = read_image()
    if initial is None:
        return
    model = PoseGenerator()
    source = model.encode(initial).float()
    model.decode(source.to(model.dtype))
    sys.stdout.buffer.write(b"OK")
    sys.stdout.buffer.flush()
    while (guide := read_image()) is not None:
        data = sys.stdin.buffer.read(GRID * GRID * 3 * 4)
        if not data:
            return
        grid = np.frombuffer(bytearray(data), dtype=np.float32).reshape(GRID, GRID, 3)
        sys.stdout.buffer.write(model.synthesize(source, guide, grid).tobytes())
        sys.stdout.buffer.flush()


if __name__ == "__main__":
    main()
