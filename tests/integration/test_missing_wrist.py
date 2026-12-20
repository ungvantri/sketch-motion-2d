"""KT05: che cổ tay -> tay không nhảy về góc ảnh, game không ghi nhận chạm giả."""

from src.games.whack_a_mole import WhackAMole
from src.motion.tracking import Smoother


def test_lost_wrist_returns_none_not_corner():
    sm = Smoother(alpha=0.5)
    assert sm.update("wrist_r", (0.7, 0.4), confidence=0.9) is not None
    assert sm.update("wrist_r", (0.0, 0.0), confidence=0.1) is None   # bị che


def test_game_ignores_missing_hand():
    game = WhackAMole(640, 480, radius=30, seed=2)
    game.target = (20, 20)                      # mục tiêu nằm ở góc ảnh
    assert game.update(None) is False           # thiếu dữ liệu -> không tính
    assert game.score == 0


def test_smoother_reduces_jitter():
    sm = Smoother(alpha=0.3)
    sm.update("p", (0.50, 0.50), 1.0)
    x, _ = sm.update("p", (0.60, 0.50), 1.0)
    assert 0.50 < x < 0.60                      # nhảy một phần, không giật hẳn
