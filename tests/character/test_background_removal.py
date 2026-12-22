"""KT01: áo trắng trên giấy trắng vẫn phải được giữ; khe giữa hai chân phải là nền."""

import numpy as np
import pytest

from src.character.background_removal import character_mask
from src.character.image_filters import denoise, fix_lighting
from tools.sample_drawings import (
    character_ground_truth,
    draw_character,
    make_paper_photo,
)


def check_mask(mask):
    assert mask[230, 200] == 255, "áo trắng bị xóa nhầm"
    assert mask[400, 200] == 0, "khe giữa hai chân phải là nền"
    assert mask[5, 5] == 0, "góc giấy phải là nền"


def test_white_shirt_clean_image():
    check_mask(character_mask(draw_character()))


def test_white_shirt_photo_with_shadow_and_noise():
    photo = make_paper_photo(draw_character())
    cleaned = denoise(fix_lighting(photo))
    check_mask(character_mask(cleaned))


@pytest.mark.parametrize("background", [(55, 39, 32), (190, 95, 32), (215, 232, 244)])
def test_uniform_backdrop_does_not_become_foreground(background):
    drawing = draw_character()
    gt = character_ground_truth()
    drawing[gt == 0] = background
    assert np.array_equal(character_mask(drawing), gt)
    assert not character_mask(np.full_like(drawing, background)).any()


def test_faint_outline_with_gap_and_a_single_pixel_wide_stroke():
    drawing = draw_character(ink=(185,) * 3)
    drawing[217:225, 163:172] = 255
    drawing[186, 358:378] = 223
    mask = character_mask(drawing)
    check_mask(mask)
    assert mask[186, 358:378].all()
    assert mask[217:225, 166:172].all()
    assert not mask[315:450, 197:204].any()


def test_heavy_shadow_with_noisy_pencil():
    drawing = make_paper_photo(draw_character(ink=(150,) * 3), shadow=0.4, noise=13)
    mask = character_mask(denoise(fix_lighting(drawing)))
    check_mask(mask)
    gt = character_ground_truth() > 0
    assert ((mask > 0) & gt).sum() / ((mask > 0) | gt).sum() > 0.96
