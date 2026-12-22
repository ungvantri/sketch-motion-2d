"""Phông riêng phải phủ kín sân khấu, giữ màu và không thay đổi tệp nguồn."""

import numpy as np
import pytest

from src.character.image_io import save_image
from src.rendering.scenery import backdrop, load_background


@pytest.mark.parametrize("h,w", [(1200, 800), (600, 1600)])
def test_crop_portrait_and_panorama_at_center(tmp_path, h, w):
    path = tmp_path / "ảnh sân khấu.png"
    source = np.zeros((h, w, 3), np.uint8)
    center = source[h // 2 - 300 : h // 2 + 300, w // 2 - 400 : w // 2 + 400]
    center[:] = (25, 45, 173)
    center[110:180, 200:270] = (172, 250, 8)
    save_image(path, source)
    original = path.read_bytes()
    scene = load_background(path)
    assert np.array_equal(backdrop(scene, 800, 600), center)
    assert backdrop(scene, 80, 60).shape == (60, 80, 3)
    assert path.read_bytes() == original


def test_transparent_pixels_are_white_and_bad_images_rejected(tmp_path):
    path = tmp_path / "alpha.png"
    source = np.zeros((3, 4, 4), np.uint8)
    save_image(path, source)
    with pytest.raises(ValueError, match="trong suốt"):
        load_background(path)
    source[:, 0] = (255, 0, 0, 128)
    source[:, -1] = (0, 0, 255, 255)
    save_image(path, source)
    image = load_background(path).bgr
    assert tuple(image[0, 0]) == (255, 127, 127)
    assert tuple(image[0, 400]) == (255, 255, 255)
    assert tuple(image[-1, -1]) == (0, 0, 255)


@pytest.mark.parametrize("suffix", ["jpg", "webp", "bmp"])
def test_read_photo_formats(tmp_path, suffix):
    path = tmp_path / f"phông nền.{suffix}"
    save_image(path, np.full((90, 160, 3), 77, np.uint8))
    assert np.all(load_background(path).bgr == 77)
