"""KT02: tô lại trên ảnh xem trước thu nhỏ phải trúng đúng pixel trên ảnh làm việc."""

import numpy as np

from src.ui.editor import MaskEditor


def test_paint_on_scaled_preview():
    mask = np.zeros((500, 400), np.uint8)
    editor = MaskEditor(mask, scale=0.5, dx=20, dy=10)       # xem trước thu nhỏ 50%
    assert editor.paint(120, 60, radius=3, add=True)         # (120-20)/0.5, (60-10)/0.5
    assert mask[100, 200] == 255


def test_margin_is_ignored():
    mask = np.zeros((500, 400), np.uint8)
    editor = MaskEditor(mask, scale=0.5, dx=20, dy=10)
    assert editor.paint(5, 5, add=True) is False             # chuột ở phần lề
    assert mask.sum() == 0
