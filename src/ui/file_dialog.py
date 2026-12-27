"""Hộp chọn ảnh, nhân vật đã lưu hoặc video điều khiển."""

import sys

from src.motion.video import VIDEO_EXTENSIONS
from src.paths import SAVED_CHARACTERS


def _place_owner(window):
    """Đặt cửa sổ cha vô hình tại tâm cửa sổ SDL, kể cả màn hình ở bên trái."""
    if sys.platform != "win32":
        return
    import ctypes
    from ctypes import wintypes

    import pygame as pg

    if not pg.display.get_init():
        return
    hwnd = pg.display.get_wm_info().get("window")
    if not hwnd:
        return
    user = ctypes.windll.user32
    rect = wintypes.RECT()
    if not user.GetWindowRect(wintypes.HWND(hwnd), ctypes.byref(rect)):
        return
    window.overrideredirect(True)
    window.attributes("-alpha", 0.0)
    window.geometry("1x1+0+0")
    window.update_idletasks()
    user.GetAncestor.restype = wintypes.HWND
    root = user.GetAncestor(wintypes.HWND(window.winfo_id()), 2)  # GA_ROOT
    if root:
        x, y = (rect.left + rect.right) // 2, (rect.top + rect.bottom) // 2
        # SetWindowPos dùng tọa độ tuyệt đối, khác với dấu trừ trong Tk geometry.
        window.deiconify()
        window.update_idletasks()
        user.SetWindowPos(wintypes.HWND(root), None, x, y, 1, 1, 0x14)


def select_path(saved=False, *, title="Chọn hình vẽ", video=False):
    from tkinter import TclError, Tk, filedialog

    folder = None
    types = [("Ảnh", "*.png *.jpg *.jpeg *.bmp *.webp"), ("Tất cả", "*.*")]
    if video:
        types = [("Video", " ".join("*" + ext for ext in VIDEO_EXTENSIONS))]
    elif saved:
        folder = SAVED_CHARACTERS
        types = [("Nhân vật", "*.sketchmotion")]
    try:
        window = Tk()
        try:
            window.withdraw()
            _place_owner(window)
            return filedialog.askopenfilename(
                parent=window,
                title="Mở nhân vật" if saved else title,
                initialdir=str(folder) if folder and folder.is_dir() else None,
                filetypes=types,
            )
        finally:
            window.destroy()
    except TclError as err:
        raise OSError("Không mở được hộp chọn tệp.") from err
