"""Chọn thiết bị cho hai tiến trình PyTorch, kể cả máy không có CUDA."""

import torch


def device():
    if torch.cuda.is_available():
        try:
            # Driver có thể thấy GPU nhưng bản PyTorch không có mã cho GPU đó.
            torch.ones(1, dtype=torch.float16, device="cuda").add_(1).item()
            return "cuda"
        except RuntimeError:
            pass
    return "cpu"


if __name__ == "__main__":
    # Kiểm tra cả các thư viện chỉ được nạp khi bấm tạo góc nhìn.
    import accelerate
    import PIL.Image
    import safetensors.torch
    from diffusers import AutoencoderKL, DDIMScheduler, UNet2DConditionModel
    from transformers import CLIPVisionModelWithProjection

    if device() == "cpu":
        print("Dùng CPU. Làm mượt và tạo góc nhìn có thể chậm.")
    else:
        print("Dùng CUDA:", torch.cuda.get_device_name())
