"""CN01, CN02. Kiểm tra giao ước màu, alpha, đường dẫn và tọa độ bàn giao."""

import json

import cv2
import numpy as np
import pytest

from src.character.background_removal import character_mask, make_rgba
from src.character.image_filters import denoise, resize_keep_ratio, to_original_coords
from src.character.image_io import load_image, save_image
from src.character.preparation import prepare_image
from src.editor.canvas import MaskEditor
from tools.sample_drawings import (
    character_ground_truth,
    draw_character,
    make_paper_photo,
)


def test_png_roundtrip_keeps_white_and_semitransparent_color(tmp_path):
    path = tmp_path / "hình vẽ.png"
    bgra = np.array([[[3, 5, 224, 128], [255, 255, 255, 255], [12, 10, 6, 0]]], np.uint8)
    save_image(path, bgra)
    prepared = prepare_image(load_image(path), photo=True, work_size=(3, 1))
    assert prepared.mask.tolist() == [[255, 255, 0]]
    assert prepared.rgba[0, 0].tolist() == [224, 5, 3, 128]
    prepared.mask[0, 0] = 0
    prepared.mask[0, 2] = 255
    assert prepared.rgba[0, :, 3].tolist() == [0, 255, 0]
    assert np.array_equal(prepared.original, bgra)


def test_rgba_converts_bgr_order_and_applies_mask_once():
    bgr = np.array([[[9, 60, 231]]], np.uint8)
    mask = np.array([[128]], np.uint8)
    assert make_rgba(bgr, mask).tolist() == [[[231, 60, 9, 128]]]
    assert make_rgba(np.dstack([bgr, mask]), mask)[0, 0, 3] == 64


def test_gray_16bit_and_invalid_file(tmp_path):
    path = tmp_path / "ảnh xám.png"
    save_image(path, np.array([[0, 32768, 65535]], np.uint16))
    assert load_image(path).tolist() == [[[0] * 3, [128] * 3, [255] * 3]]
    path.write_bytes(b"")
    with pytest.raises(ValueError):
        load_image(path)
    with pytest.raises(FileNotFoundError):
        load_image(tmp_path / "missing.jpg")


def test_transparent_color_does_not_leak_during_resizing():
    src = np.array([[[255, 0, 0, 0], [0, 0, 255, 255]]], np.uint8)
    out, s, dx, dy = resize_keep_ratio(src, 4, 4)
    assert out[1, 1].tolist() == [0, 0, 255, 64]
    assert (s, dx, dy) == (2, 0, 1)
    assert not out[0, :, 3].any()


def test_export_uses_edited_mask_and_preserves_transform(tmp_path):
    drawing = cv2.resize(draw_character(), (800, 800))
    item = prepare_image(drawing)
    assert item.bounds == (0, 50, 400, 400)
    assert to_original_coords(200, 250, item.scale, *item.bounds[:2]) == (400, 400)
    assert item.mask[250, 200] == 255
    item.mask[250, 200] = 0
    item.export(tmp_path, {"hip": (200, 300)}, (800, 600))
    meta = json.loads((tmp_path / "character_transform.json").read_text(encoding="utf-8"))
    assert (meta["scale"], meta["dx"], meta["dy"]) == (0.5, 0, 50)
    assert np.array_equal(load_image(tmp_path / "character_original.png"), drawing)
    bgra = load_image(tmp_path / "character_rgba.png")
    assert np.array_equal(bgra[..., 3], item.mask)
    assert np.array_equal(cv2.cvtColor(bgra, cv2.COLOR_BGRA2RGBA), item.rgba)


def test_brush_stays_inside_content_and_fills_fast_drag():
    mask = np.zeros((500, 400), np.uint8)
    editor = MaskEditor(mask, 0.5, 10, 20, (0, 50, 400, 400))
    assert not editor.paint(110, 44)
    assert editor.paint(110, 45, previous=(60, 45))
    assert not mask[:50].any()
    assert np.all(mask[50, 100:201] == 255)


def test_stroke_through_corner_does_not_flood_wrong_region():
    drawing = draw_character()
    drawing[:8, :8] = 0
    mask = character_mask(drawing)
    assert mask[0, 0] == mask[230, 200] == 255
    assert mask[0, -1] == mask[400, 200] == 0


def test_strong_shadow_preserves_shirt_and_gap_after_filtering():
    photo = make_paper_photo(draw_character(ink=(110,) * 3), shadow=0.4)
    raw = character_mask(photo)
    prepared = prepare_image(photo, photo=True)
    gt = character_ground_truth() > 0
    mask = prepared.mask > 0
    assert (mask & gt).sum() / (mask | gt).sum() > 0.95
    assert mask[172:300, 172:228].all()
    assert not mask[310:450, 198:203].any()
    assert raw[400, 200] != prepared.mask[400, 200]
    assert np.array_equal(photo, prepared.drawing)


def test_thin_stroke_survives_but_isolated_noise_does_not():
    drawing = draw_character()
    drawing[186, 358:378] = drawing[30, 30] = 20
    assert not np.any(denoise(drawing, protect_strokes=False)[186, 360:378] < 255)
    p = prepare_image(drawing, photo=True)
    assert p.mask[186, 358:378].all()
    assert p.mask[30, 30] == 0
