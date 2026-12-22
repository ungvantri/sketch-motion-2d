"""Hộp chọn ảnh dùng chung cho nhân vật và phông sân khấu."""

from src.paths import SAVED_CHARACTERS


def select_path(saved=False, *, title="Chọn hình vẽ"):
    from tkinter import TclError, Tk, filedialog

    try:
        window = Tk()
        try:
            window.withdraw()
            return filedialog.askopenfilename(
                parent=window,
                title="Mở nhân vật" if saved else title,
                initialdir=str(SAVED_CHARACTERS) if saved and SAVED_CHARACTERS.is_dir() else None,
                filetypes=[("Nhân vật", "*.sketchmotion")]
                if saved
                else [("Ảnh", "*.png *.jpg *.jpeg *.bmp *.webp"), ("Tất cả", "*.*")],
            )
        finally:
            window.destroy()
    except TclError as err:
        raise OSError("Không mở được hộp chọn ảnh.") from err
