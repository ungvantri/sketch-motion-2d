"""KT07: chạm một mục tiêu rồi giữ tay tại đó -> điểm chỉ tăng một lần."""

from src.games.whack_a_mole import WhackAMole


def test_hold_hand_scores_once():
    game = WhackAMole(640, 480, radius=30, seed=1)
    hand = game.target                      # đặt tay ngay trên mục tiêu
    assert game.update(hand) is True
    for _ in range(30):                     # giữ yên tay nhiều khung hình
        game.update(hand)
    assert game.score == 1


def test_miss_does_not_score():
    game = WhackAMole(640, 480, radius=30, seed=1)
    far = (game.target[0] + 200, game.target[1])
    assert game.update(far) is False and game.score == 0
