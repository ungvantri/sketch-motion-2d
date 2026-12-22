"""Hộp chọn ảnh, nhân vật đã lưu hoặc video điều khiển."""

from src.motion.video import VIDEO_EXTENSIONS
from src.paths import OUTPUTS, SAVED_CHARACTERS


def select_path(saved=False, *, title="Chọn hình vẽ", video=False):
    from tkinter import TclError, Tk, filedialog

    folder = None
    types = [("Ảnh", "*.png *.jpg *.jpeg *.bmp *.webp"), ("Tất cả", "*.*")]
    if video:
        folder = OUTPUTS.parent / "test-app"
        types = [("Video", " ".join("*" + ext for ext in VIDEO_EXTENSIONS))]
    elif saved:
        folder = SAVED_CHARACTERS
        types = [("Nhân vật", "*.sketchmotion")]
    try:
        window = Tk()
        try:
            window.withdraw()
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
