"""Gợi ý khớp tự động phải gần vị trí đúng; mặt nạ trống phải báo lỗi rõ ràng."""

import math

import numpy as np
import pytest

from src.character.background_removal import character_mask
from src.character.image_filters import denoise, fix_lighting
from src.rigging.mask_pose import REST_JOINTS, suggest_joints
from tools.sample_drawings import draw_character, make_paper_photo


def max_error(joints):
    return max(math.dist(joints[k], REST_JOINTS[k]) for k in REST_JOINTS)


def test_suggest_on_clean_drawing():
    assert max_error(suggest_joints(character_mask(draw_character()))) < 6


def test_suggest_on_shadowed_photo():
    photo = denoise(fix_lighting(make_paper_photo(draw_character())))
    assert max_error(suggest_joints(character_mask(photo))) < 8


def test_empty_mask_raises():
    with pytest.raises(ValueError):
        suggest_joints(np.zeros((500, 400), np.uint8))


def test_broken_leg_contours_request_manual_edit():
    mask = np.zeros((90, 80), np.uint8)
    mask[10, :] = mask[11:50, 35:45] = 255
    mask[50, :15] = mask[50, 65:] = mask[85, 40] = 255
    with pytest.raises(ValueError):
        suggest_joints(mask)
