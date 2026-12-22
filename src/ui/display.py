"""Chuyển BGR sang bề mặt PyGame và vẽ bảng điểm của khung hình."""

import numpy as np
import pygame as pg

from src.ui.studio import INK, WHITE, box, clear_cache, font, label


def bgr_to_surface(frame_bgr):
    """Chia sẻ vùng nhớ BGR của khung hình cho lần blit tiếp theo."""
    frame = np.ascontiguousarray(frame_bgr)
    return pg.image.frombuffer(frame, (frame.shape[1], frame.shape[0]), "BGR")


def show(screen, frame_bgr, text=""):
    """Dùng được trên cả bề mặt sân khấu và cửa sổ chụp minh chứng."""
    screen.blit(bgr_to_surface(frame_bgr), (0, 0))
    if text and screen is pg.display.get_surface():
        title, _, source = text.partition("\n")
        mode, *score = title.split(" | ")
        bar = "    /    ".join(score)
        bar = mode + ("    /    " + bar if score else "")
        if bar:
            width = font(16, 750).size(bar)[0] + 32
            box(screen, (18, 18, width, 40), "#FFFEF5", 4)
            label(screen, bar, 34, 38, 16, INK, 750)
        if screen is pg.display.get_surface() and source:
            box(screen, (18, 66, font(14, 750).size(source)[0] + 32, 32), INK, 4)
            label(screen, source, 34, 82, 14, WHITE, 750)
    if screen is pg.display.get_surface():
        pg.display.flip()


def close_display():
    clear_cache()
    pg.quit()
