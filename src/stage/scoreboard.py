"""Bảng điểm ngoài dữ liệu quay, phản hồi khi chơi và kết quả cuối lượt."""

import pygame as pg

from src.ui.studio import ACCENT, BG, INK, MUTED, STAGE, WHITE, box, disk, label

CREAM = "#FFFAEB"
MINT = "#8CE8C6"
YELLOW = "#FFDB68"
EVENTS = {"shield": "Nhặt được khiên", "blocked": "Khiên đã đỡ đòn", "hit": "Mất 1 mạng"}


def _heart(s, x, y, alive):
    color = "#FA624A" if alive else "#666D65"
    disk(s, x - 5, y - 3, 6, color)
    disk(s, x + 5, y - 3, 6, color)
    pg.draw.polygon(s, color, [(x - 11, y - 2), (x, y + 10), (x + 10, y - 2)])


def _flash(s, text, center, color=CREAM):
    x, y = center
    label(s, text, x + 1, y + 2, 21, INK, 950, "center")
    label(s, text, x, y, 21, color, 950, "center")


def scoreboard(s, app, waiting=False):
    game = app.game
    if app.mode == "whack":
        box(s, (16, 16, 160, 50), INK, 10)
        label(s, "Điểm", 30, 41, 15, CREAM, 750)
        label(s, game.score, 161, 40, 23, YELLOW, 950, "midright")
        seconds = (game.remaining + 29) // 30
        box(s, (339, 16, 122, 50), INK, 10)
        label(s, f"00:{seconds:02d}", 400, 38, 21, CREAM, 950, "center")
        color = MINT if seconds > 10 else "#FF826C"
        box(s, (352, 56, max(1, round(96 * game.remaining / game.ROUND_FRAMES)), 4), color, 2)
        box(s, (590, 16, 194, 50), INK, 10)
        label(s, f"Chuỗi  {game.streak}", 605, 41, 16, CREAM, 750)
        box(s, (718, 25, 56, 32), YELLOW, 6)
        label(s, f"×{game.multiplier}", 746, 41, 18, INK, 950, "center")
        if game.feedback:
            (x, y), gain, ttl = game.feedback
            _flash(s, f"+{gain}" if gain else "Trượt", (x, y - 32 + ttl), YELLOW if gain else CREAM)
    else:
        box(s, (16, 16, 200, 50), INK, 10)
        label(s, "Né được", 31, 41, 15, CREAM, 750)
        label(s, f"{game.score} / {game.GOAL}", 202, 41, 18, YELLOW, 950, "midright")
        box(s, (652, 16, 132, 50), INK, 10)
        for n in range(game.LIVES):
            _heart(s, 684 + n * 34, 41, n < game.lives)
        if game.shield:
            box(s, (559, 16, 84, 50), "#096B64", 10)
            label(s, "Khiên", 601, 41, 16, WHITE, 750, "center")
        if game.grace and not game.shield:
            pg.draw.rect(s, "#FEA851", s.get_rect(), max(1, game.grace // 5))
        if game.feedback and not waiting:
            box(s, (296, 16, 208, 50), INK, 10)
            label(s, EVENTS[game.feedback[0]], 400, 41, 16, YELLOW, 750, "center")
    if waiting:
        box(s, (201, 520, 398, 48), INK, 8)
        hint = "Đưa tay vào khung webcam" if app.mode == "whack" else "Lùi lại để webcam thấy cả hai bên hông"
        label(s, hint, 400, 544, 16, WHITE, 750, "center")


def results(ui, app):
    game = app.game
    cx, cy = STAGE.center
    if app.mode == "whack":
        title = "Hết giờ!"
        stats = f"Trúng {game.hits}  ·  Trượt {game.misses}  ·  Chuỗi tốt nhất {game.best_streak}"
    else:
        title = "Vượt thử thách!" if game.lives else "Hết mạng"
        stats = f"Né {game.score}/{game.GOAL} vật cản  ·  Cấp {game.level}"
    s = ui.surface
    box(s, (cx - 214, cy - 139, 428, 278), BG, 12, shadow=True)
    label(s, title, cx, cy - 99, 22, INK, 950, "center")
    label(s, f"{game.score} điểm", cx, cy - 48, 34, ACCENT, 950, "center")
    label(s, stats, cx, cy - 4, 16, INK, 750, "center", 388)
    label(s, f"Kỷ lục tại sân khấu này  ·  {app.records[app.mode]}", cx, cy + 31, 14, MUTED, 550, "center")
    ui.button("to_preview", (cx - 186, cy + 64, 177, 48), "Xem thử", "play", "outline")
    ui.button("again", (cx + 9, cy + 64, 177, 48), "Chơi lại", "restart", "primary")
