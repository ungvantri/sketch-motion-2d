"""KT01: áo trắng trên giấy trắng vẫn phải được giữ; khe giữa hai chân phải là nền."""

from src.character.background_removal import character_mask
from src.character.image_filters import denoise, fix_lighting
from tools.sample_drawings import draw_character, make_paper_photo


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
