"""Chọn phông có sẵn hoặc thêm ảnh riêng trong phiên chỉnh nhân vật."""

import cv2
import numpy as np
import pygame as pg

from src.rendering.scenery import SCENES, CustomBackground, backdrop, load_background
from src.ui.display import bgr_to_surface
from src.ui.file_dialog import select_path
from src.ui.studio import ACCENT, BG, INK, box, label


class BackgroundPicker:
    def __init__(self, current, backgrounds):
        self.backgrounds = backgrounds
        self.thumbnails = {}
        self.offset = 0
        if isinstance(current, CustomBackground):
            self._reveal(current)

    def _reveal(self, scene):
        if scene not in self.backgrounds:
            self.backgrounds.append(scene)
        # Bốn ảnh vừa một hàng. Từ ảnh thứ năm, dành chỗ cho hai mũi tên.
        if len(self.backgrounds) > 1:
            self.offset = self.backgrounds.index(scene) + 1

    def choose(self, ui, event, action, key):
        if action == "previous_background":
            self.offset = max(0, self.offset - 1)
        elif action == "next_background":
            self.offset = min(len(self.backgrounds), self.offset + 1)
        elif action in SCENES or isinstance(action, CustomBackground):
            return action
        elif action == "add_background" or key == pg.K_b or event.type == pg.DROPFILE:
            try:
                path = event.file if event.type == pg.DROPFILE else select_path(title="Chọn ảnh làm phông nền")
                if not path:
                    return None
                scene = load_background(path)
            except ImportError:
                ui.notify("Không có hộp chọn tệp. Hãy kéo ảnh vào sân khấu.")
                return None
            except OSError:
                ui.notify("Không mở được ảnh. Hãy kéo thả một ảnh khác vào sân khấu.")
                return None
            except (ValueError, cv2.error):
                ui.notify("Phông nền không hợp lệ. Chọn ảnh PNG, JPG, WebP hoặc BMP có nội dung.")
                return None
            for item in self.backgrounds:
                if np.array_equal(item.bgr, scene.bgr):
                    scene = item
                    break
            self._reveal(scene)
            return scene
        return None

    def draw(self, ui, current):
        s = ui.surface
        label(s, "Phông nền", 892, 520, 16, INK, 750)
        ui.button("add_background", (1029, 502, 127, 36), "Thêm ảnh", "plus", "outline", size=14)
        scenes = [*SCENES, *self.backgrounds]
        if len(scenes) > 4:
            if self.offset:
                ui.button("previous_background", (888, 554, 30, 48), symbol="back")
            if self.offset + 3 < len(scenes):
                ui.button("next_background", (1130, 554, 30, 48), symbol="right")
            scenes = scenes[self.offset : self.offset + 3]
            width, gap = 60, 10
        elif len(scenes) == 4:
            width, gap = 56, 12
        else:
            width, gap = 80, 10
        left = 1024 - (len(scenes) * width + (len(scenes) - 1) * gap) // 2
        for i, scene in enumerate(scenes):
            r = pg.Rect(left + i * (width + gap), 0, width, width * 3 // 4)
            r.centery = 578
            if ui.zone(scene, r) or scene == current:
                box(s, r.inflate(8, 8), ACCENT, 4)
                box(s, r.inflate(4, 4), BG, 3)
            key = scene, width
            if key not in self.thumbnails:
                self.thumbnails[key] = bgr_to_surface(backdrop(scene, *r.size))
            s.blit(self.thumbnails[key], r)
