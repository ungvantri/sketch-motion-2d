"""Vùng xem mặt nạ. Phóng ảnh gốc, giữ cọ trong hệ tọa độ ảnh làm việc."""

import cv2
import numpy as np
import pygame as pg

from src.editor.controls import preview, sheet
from src.ui.studio import STAGE


class MaskViewport:
    LEVELS = (0.5, 1.0, 1.14, 1.5, 2, 3, 4, 6, 8)
    FIT = 2
    # Chừa cột công cụ bên trái, không vẽ lên panel nhóm hoặc thanh dưới.
    AREA = pg.Rect(190, 115, 620, 570)

    def __init__(self, shape):
        self.size = shape[1], shape[0]
        self.index = self.FIT
        self.rect = pg.Rect(0, 0, *self.size)
        self.fit()

    @property
    def scale(self):
        return self.LEVELS[self.index]

    @property
    def visible(self):
        return self.rect.clip(self.AREA)

    def fit(self):
        self.index = self.FIT
        self.rect.size = tuple(round(v * self.scale) for v in self.size)
        self.rect.center = STAGE.center

    def pan(self, dx, dy):
        if self.index <= self.FIT:
            return
        self.rect.move_ip(dx, dy)
        # Giới hạn vùng xem trong ảnh, canh giữa trục nào còn đủ chỗ.
        self.rect.topleft = tuple(
            round((lo + hi - size) / 2)
            if size <= hi - lo
            else min(lo, max(hi - size, p))
            for p, size, lo, hi in zip(
                self.rect.topleft,
                self.rect.size,
                self.AREA.topleft,
                self.AREA.bottomright,
            )
        )

    def zoom(self, delta, pointer=None):
        old = self.scale
        index = min(len(self.LEVELS) - 1, max(0, self.index + delta))
        if index == self.index:
            return
        anchor = pointer or self.visible.center
        x, y = (anchor[0] - self.rect.x) / old, (anchor[1] - self.rect.y) / old
        self.index = index
        self.rect.size = tuple(round(v * self.scale) for v in self.size)
        if index <= self.FIT:
            self.rect.center = STAGE.center
            return
        cx, cy = pointer or self.AREA.center
        self.rect.topleft = round(cx - x * self.scale), round(cy - y * self.scale)
        self.pan(0, 0)

    def render(self, drawing, mask, mode, bg, prepared):
        """Chỉ dựng vùng nhìn thấy, kể cả khi phóng 800% ảnh độ phân giải cao."""
        area = self.visible
        if self.index <= self.FIT:
            pixels = preview(
                drawing, mask if mode == 0 else np.full_like(mask, 255), bg
            )
            return pg.transform.smoothscale(pixels, area.size)
        x = (
            np.arange(area.width, dtype=np.float32) + area.x - self.rect.x + 0.5
        ) / self.scale
        y = (
            np.arange(area.height, dtype=np.float32) + area.y - self.rect.y + 0.5
        ) / self.scale
        ix, iy = x.astype(int), y.astype(int)
        alpha = (
            mask[np.ix_(iy, ix)]
            if mode == 0
            else np.full((len(y), len(x)), 255, np.uint8)
        )
        source = drawing
        if prepared is not None and mode != 2:
            source = prepared.original
            left, top, width, height = prepared.bounds
            x = (x - left) * (source.shape[1] / width)
            y = (y - top) * (source.shape[0] / height)
            # Mặt nạ chưa sửa dùng đúng alpha của ảnh xuất PNG. Nét sửa
            # giữ nguyên bề rộng trên lưới 400 × 500 của trình chỉnh sửa.
            if mode == 0 and prepared.source_alpha is not None:
                u, v = ix - left, iy - top
                valid = np.ix_((v >= 0) & (v < height), (u >= 0) & (u < width))
                base = prepared.work_alpha()[
                    np.ix_(v.clip(0, height - 1), u.clip(0, width - 1))
                ]
                original = prepared.source_alpha[
                    np.ix_(
                        y.astype(int).clip(0, source.shape[0] - 1),
                        x.astype(int).clip(0, source.shape[1] - 1),
                    )
                ]
                alpha[valid] = np.where(
                    alpha[valid] == base[valid], original[valid], alpha[valid]
                )
        mx, my = np.meshgrid(x - 0.5, y - 0.5)
        crop = cv2.remap(
            source, mx, my, cv2.INTER_LINEAR, borderValue=(255, 255, 255, 255)
        )
        return preview(crop, alpha, bg)

    def draw(self, surface, sprite):
        sheet(surface, self.visible)
        surface.blit(sprite, self.visible)
