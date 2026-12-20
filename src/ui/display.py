"""Hiển thị bằng PyGame."""

import cv2
import numpy as np
import pygame


def bgr_to_surface(frame_bgr):
    """OpenCV dùng BGR còn PyGame dùng RGB; ngoài ra PyGame đọc mảng theo (x, y)."""
    rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
    return pygame.surfarray.make_surface(np.transpose(rgb, (1, 0, 2)))


# Font mặc định của PyGame thiếu chữ có dấu tiếng Việt, nên ưu tiên các font có hỗ trợ.
VIETNAMESE_FONTS = "arial,tahoma,segoeui,dejavusans,notosans,liberationsans,freesans"
_font = None


def show(screen, frame_bgr, text=""):
    """Vẽ một khung hình và dòng chữ trạng thái (điểm số...) lên cửa sổ."""
    global _font
    screen.blit(bgr_to_surface(frame_bgr), (0, 0))
    if text:
        if _font is None:
            _font = pygame.font.SysFont(VIETNAMESE_FONTS, 18, bold=True)
        for i, line in enumerate(text.split("\n")):             # hỗ trợ nhiều dòng
            screen.blit(_font.render(line, True, (255, 255, 0)), (10, 10 + 24 * i))
    pygame.display.flip()
