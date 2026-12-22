"""Tách ảnh có phông phức tạp mà vẫn giữ quy trình giấy, PNG và tệp đã sửa."""

import cv2
import numpy as np
import pytest

from src.character import preparation, subject_mask
from src.character.image_io import load_image
from src.character.mochi import mochi
from src.character.project import open_character
from src.character.storage import load_character, save_character
from src.paths import BACKGROUNDS, SUBJECT_MODEL
from src.rendering.compositor import alpha_over
from tools.sample_drawings import draw_character, make_paper_photo


def scene():
    return cv2.resize(load_image(BACKGROUNDS / "valley.png")[..., :3], (240, 400))


@pytest.mark.parametrize("photo", [False, True])
def test_scene_uses_unfiltered_content_and_never_selects_padding(monkeypatch, photo):
    image = scene()
    saved = image.copy()
    seen = []

    def infer(content):
        seen.append(content.copy())
        result = np.zeros(content.shape[:2], np.uint8)
        result[40:460, 40:260] = 255
        return result

    monkeypatch.setattr(preparation, "subject_mask", infer)
    item = preparation.prepare_image(image, photo=photo)
    assert item.bounds == (50, 0, 300, 500)
    assert len(seen) == 1 and np.array_equal(seen[0], item.drawing[:, 50:350])
    assert item.mask[200, 200] == 255 and not item.mask[:, :50].any()
    assert not item.mask[:, 350:].any()
    assert np.array_equal(image, saved)


def test_paper_transparent_png_and_saved_character_skip_the_model(monkeypatch, tmp_path):
    p = open_character()
    p.origin = "file"
    p.prepared = preparation.prepare_image(scene(), auto_subject=False)
    p.prepared.mask[100:120, 100:120] = 0
    path = save_character(p, p.scene, tmp_path)

    def unexpected(*args):
        pytest.fail("Không được tách chủ thể lần nữa.")

    monkeypatch.setattr(preparation, "subject_mask", unexpected)
    assert np.array_equal(load_character(path).prepared.mask, p.prepared.mask)
    preparation.prepare_image(mochi())
    preparation.prepare_image(draw_character())
    preparation.prepare_image(make_paper_photo(draw_character()), photo=True)


def test_missing_weights_keep_classical_result_and_report_reason(monkeypatch, tmp_path):
    missing = tmp_path / "not-found.onnx"
    monkeypatch.setattr(preparation, "subject_mask", lambda img: subject_mask.subject_mask(img, missing))
    result = preparation.prepare_image(scene())
    assert "U²-NetP" in result.mask_note
    assert np.array_equal(result.mask, preparation.prepare_image(scene(), auto_subject=False).mask)


def test_small_distractor_and_original_transparency_are_removed():
    scores = np.zeros((100, 100), np.float32)
    scores[10:90, 10:50] = 1
    scores[75:86, 78:90] = 1
    image = np.full((100, 100, 4), 255, np.uint8)
    image[30:40, 20:40, 3] = 0
    mask = subject_mask._main_region(scores, image)
    assert mask[28, 35] == 255
    assert mask[80, 82] == mask[33, 29] == 0
    assert set(np.unique(mask)) == {0, 255}


@pytest.mark.parametrize("score", [0.0, 1.0, np.nan])
def test_unusable_predictions_do_not_replace_a_mask(score):
    with pytest.raises(subject_mask.SubjectError):
        subject_mask._main_region(np.full((40, 30), score, np.float32), np.zeros((40, 30, 3), np.uint8))


@pytest.mark.skipif(not SUBJECT_MODEL.is_file(), reason="Chưa tải U²-NetP.")
def test_model_on_character_over_colored_landscape():
    bg = cv2.resize(scene(), (400, 500))
    sprite = mochi()
    image = alpha_over(bg, sprite)
    item = preparation.prepare_image(image)
    actual = item.mask > 0
    expected = sprite[..., 3] > 127
    assert (actual & expected).sum() / (actual | expected).sum() > 0.80
    assert actual[240, 200] and not actual[5, 5]
