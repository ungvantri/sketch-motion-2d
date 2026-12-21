"""KT07: chạm một mục tiêu rồi giữ tay tại đó -> điểm chỉ tăng một lần."""

from src.games.whack_a_mole import WhackAMole, hand_tip


def test_hold_hand_scores_once():
    game = WhackAMole(640, 480, radius=30, seed=1)
    hand = game.target  # đặt tay ngay trên mục tiêu
    assert game.update(hand) is True
    for _ in range(30):  # giữ yên tay nhiều khung hình
        game.update(hand)
    assert game.score == 1


def test_miss_does_not_score():
    game = WhackAMole(640, 480, radius=30, seed=1)
    far = (game.target[0] + 200, game.target[1])
    assert game.update(far) is False and game.score == 0


def test_hand_tip_extends_past_wrist():
    tip = hand_tip({"elbow_r": (0, 0), "wrist_r": (10, 0)}, "r", extra=15)
    assert tip == (25, 0)


def test_two_hands_never_hit_two_targets_in_one_frame():
    game = WhackAMole(800, 600, seed=8)
    first = game.target
    # Tìm trước mục tiêu kế tiếp với cùng seed để đặt tay thứ hai đúng chỗ.
    preview = WhackAMole(800, 600, seed=8)
    preview.update(first)
    joints = {}
    for side, (x, y) in (("r", first), ("l", preview.target)):
        joints[f"elbow_{side}"] = (x - 40, y)
        joints[f"wrist_{side}"] = (x - 15, y)

    assert not game.check_hands(joints, set())
    assert game.check_hands(joints, {"l", "r"})
    assert game.score == 1 and game.target == preview.target
    assert game.check_hands(joints, {"l"})
    assert game.score == 2
