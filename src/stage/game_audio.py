"""Âm báo ngắn theo sự kiện trò chơi. Không ghi âm và không đổi âm lượng hệ thống."""

import numpy as np
import pygame as pg


class GameAudio:
    def __init__(self):
        self.device = pg.mixer.get_init()
        if self.device and self.device[1] != -16:
            self.device = None
        self.enabled = bool(self.device)
        self.sounds = {}

    def _play(self, *notes):
        if notes not in self.sounds:
            rate, _, channels = self.device
            t = np.arange(round(rate * 0.085)) / rate
            envelope = np.sin(np.pi * t / 0.085) ** 2
            samples = np.concatenate([np.sin(2 * np.pi * hz * t) * envelope for hz in notes])
            data = np.repeat((samples * 4900).astype(np.int16), channels)
            self.sounds[notes] = pg.mixer.Sound(buffer=data.tobytes())
        self.sounds[notes].play()

    def update(self, app):
        if not self.enabled:
            return
        game = app.game
        if game.finished:
            if app.mode == "obstacle" and not game.lives:
                self._play(392, 294, 196)
            else:
                self._play(523, 659, 784, 1047)
        elif app.mode == "whack":
            if game.feedback and game.feedback[-1] == game.FEEDBACK_FRAMES:
                if game.feedback[1]:
                    self._play(523, (659, 784, 988)[game.multiplier - 1])
                else:
                    self._play(247, 196)
            elif game.remaining <= 90 and game.remaining % 30 == 0:
                self._play(440)
        elif game.feedback and game.feedback[-1] == game.FEEDBACK_FRAMES:
            if game.feedback[0] == "hit":
                self._play(175, 131)
            else:
                self._play(784, 1175)
        elif game.warning and game.next_spawn - app.frame_no == game.WARNING:
            self._play(880 if game.warning[1] else 330)
