"""Sinh các ảnh 2D với Stable Zero123 trong một tiến trình độc lập, chạy ngoại tuyến."""

import argparse
import gc
import math
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Thread
from time import sleep

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"


def _watch_cancel(dest):
    # Chỉ chạy trong tiến trình AI. Kể cả khi đang import hoặc nạp GPU,
    # tiến trình chính vẫn giữ ảnh gốc, bộ góc cũ và dọn thư mục tạm.
    while True:
        if (dest / "cancel").exists():
            os._exit(1)
        sleep(0.08)


def _verify(folder):
    from tools.download_views import FILES, valid

    for name, digest in FILES.items():
        if not valid(folder / name, digest):
            raise ValueError(f"Thiếu hoặc sai trọng số {name}. Chạy python -m tools.download_views.")


def generate(folder, source, dest, angles, steps, seed):
    def check_cancelled():
        if (dest / "cancel").exists():
            raise SystemExit(1)

    print("PHASE Đang mở thư viện và kiểm tra mô hình", flush=True)
    with ThreadPoolExecutor(max_workers=1) as pool:
        verified = pool.submit(_verify, folder)
        import numpy as np
        import torch
        from diffusers import AutoencoderKL, DDIMScheduler, UNet2DConditionModel
        from PIL import Image
        from safetensors.torch import load_file
        from transformers import CLIPVisionModelWithProjection

        verified.result()
    check_cancelled()
    cuda = torch.cuda.is_available()
    device = "cuda" if cuda else "cpu"
    dtype = torch.float16 if cuda else torch.float32
    torch.set_num_threads(min(6, os.cpu_count() or 1))
    flags = {
        "local_files_only": True,
        "use_safetensors": True,
        "low_cpu_mem_usage": True,
    }

    def release():
        gc.collect()
        if cuda:
            torch.cuda.empty_cache()

    def tensor(image):
        a = np.array(image, dtype=np.float32) / 255
        return torch.from_numpy(a).permute(2, 0, 1).unsqueeze(0).to(device)

    print("Device", device, flush=True)
    dest.mkdir(parents=True, exist_ok=True)
    with Image.open(source) as img:
        rgba = img.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, "white")
        rgb = Image.alpha_composite(bg, rgba).convert("RGB")
    rgb = rgb.resize((256, 256), Image.Resampling.LANCZOS)
    with torch.inference_mode():
        print(f"PHASE Đang phân tích đầu nhân vật ({device.upper()})", flush=True)
        # Tách từng bước để không giữ cả ba mạng trên GPU 4 GB cùng lúc.
        encoder = (
            CLIPVisionModelWithProjection.from_pretrained(
                folder / "image_encoder", **flags, torch_dtype=dtype
            )
            .eval()
            .to(device)
        )
        clip = tensor(rgb.resize((224, 224), Image.Resampling.BICUBIC))
        mean = clip.new_tensor([0.48145466, 0.4578275, 0.40821073])[None, :, None, None]
        std = clip.new_tensor([0.26862954, 0.26130258, 0.27577711])[None, :, None, None]
        features = encoder(((clip - mean) / std).to(dtype)).image_embeds
        del encoder
        release()
        check_cancelled()
        print("PHASE Đang mã hóa ảnh", flush=True)

        # VAE ở float32 để tránh tràn số trên một số card đời cũ.
        vae = AutoencoderKL.from_pretrained(
            folder / "vae", **flags, torch_dtype=torch.float32
        ).eval()
        vae.to(device)
        context = vae.encode(tensor(rgb) * 2 - 1).latent_dist.mode().to(dtype)
        vae.to("cpu")
        release()
        check_cancelled()
        print("PHASE Đang nạp mô hình tạo góc", flush=True)
        weights = load_file(
            str(folder / "clip_camera_projection/diffusion_pytorch_model.safetensors")
        )
        net = UNet2DConditionModel.from_pretrained(
            folder / "unet", **flags, torch_dtype=dtype
        )
        net.eval().to(device)
        scheduler = DDIMScheduler.from_pretrained(
            folder / "scheduler", local_files_only=True
        )
        results = []
        for index, angle in enumerate(angles):
            # Lệnh sân khấu là hướng nhân vật. Mô hình nhận hướng của máy ảnh.
            phi = math.radians(-angle)
            # Stable Zero123 dùng góc cực của ảnh nguồn ở chiều cuối, ảnh đứng ngang tầm mắt.
            view = features.new_tensor([[0, math.sin(phi), math.cos(phi), math.pi / 2]])
            encoded = torch.nn.functional.linear(
                torch.cat((features, view), 1),
                weights["proj.weight"].to(features),
                weights["proj.bias"].to(features),
            ).unsqueeze(1)
            cond = torch.cat((encoded, torch.zeros_like(encoded)))
            source_latents = torch.cat((context, torch.zeros_like(context)))
            rng = torch.Generator(device=device).manual_seed(seed)
            z = torch.randn(context.shape, device=device, dtype=dtype, generator=rng)
            scheduler.set_timesteps(steps, device=device)
            for step, t in enumerate(scheduler.timesteps):
                check_cancelled()
                x = torch.cat((z.expand(2, -1, -1, -1), source_latents), dim=1)
                pred, base = net(x, t, encoder_hidden_states=cond).sample.chunk(2)
                z = scheduler.step(base + 4 * (pred - base), t, z).prev_sample
                if step % 4 == 0:
                    print(
                        "STEP",
                        index * steps + step + 1,
                        len(angles) * steps,
                        flush=True,
                    )
            results.append((angle, z.float()))
        del net
        print("PHASE Đang dựng ảnh các góc", flush=True)
        release()
        vae.to(device)
        for angle, z in results:
            out = vae.decode(z / vae.config.scaling_factor).sample
            if not torch.isfinite(out).all():
                raise ValueError("Không dựng được ảnh. Hãy thử lại.")
            pixels = (
                ((out[0].permute(1, 2, 0) + 1) * 127.5).round().clamp(0, 255).byte()
            )
            Image.fromarray(pixels.cpu().numpy()).save(dest / f"{angle}.png")
        if cuda:
            print(
                "Peak MiB", round(torch.cuda.max_memory_allocated() / 2**20), flush=True
            )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("dest", type=Path)
    ap.add_argument("--angles", type=int, nargs="+", default=[-35, 35, -60, 60])
    ap.add_argument("--steps", type=int, default=30)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    Thread(target=_watch_cancel, args=(args.dest,), daemon=True).start()
    from tools.download_views import FOLDER

    generate(FOLDER, args.source, args.dest, args.angles, args.steps, args.seed)


if __name__ == "__main__":
    main()
