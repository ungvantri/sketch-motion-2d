"""Các lớp chỉnh sửa: không cần cửa sổ PyGame."""

import numpy as np

from src.ui.editor import DrawingCanvas, JointEditor, View


def test_view_roundtrip():
    v = View(1.5, 25, 10)
    assert np.allclose(v.to_image(*v.to_screen(100, 200)), (100, 200))


def test_drawing_canvas_draws_dark_line():
    c = DrawingCanvas(100, 100)
    c.stroke((10, 10), (90, 10))
    assert c.img[10, 50].max() < 60
    c.clear()
    assert c.img.min() == 255


def test_joint_drag_in_scaled_preview():
    view = View(1.5, 0, 0)
    ed = JointEditor({"elbow_r": (200, 100), "wrist_r": (300, 100)}, view)
    assert ed.press(300 + 3, 150 - 2) == "elbow_r"          # (200,100)*1.5 = (300,150)
    ed.drag(330, 180)                                          # kéo tới (330,180) trên màn hình
    ed.release()
    assert np.allclose(ed.result()["elbow_r"], (220, 120))     # = (330/1.5, 180/1.5)
    assert np.allclose(ed.result()["wrist_r"], (300, 100))     # khớp khác đứng yên


def test_press_far_from_any_joint_selects_nothing():
    ed = JointEditor({"hip": (50, 50)})
    assert ed.press(200, 200) is None
    ed.drag(10, 10)                                            # không có khớp nào bị kéo
    assert ed.result()["hip"] == (50.0, 50.0)
