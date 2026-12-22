"""KT07: chạm một mục tiêu rồi giữ tay tại đó -> điểm chỉ tăng một lần."""

import numpy as np

from src.games.whack_a_mole import WhackAMole, hand_contact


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
    joints = {"elbow_r": (20, 10), "wrist_r": (60, 10)}
    alpha = np.zeros((9, 80), np.uint8)
    layer = (alpha, 20, 6)
    alpha[4, 64] = 255
    assert hand_contact(joints, "r", layer, (84, 10), 2) == (84, 10)
    assert hand_contact(joints, "r", layer, (75, 10), 2) is None
    alpha[4, 10] = 255
    assert hand_contact(joints, "r", layer, (30, 10), 2) is None


def test_two_hands_never_hit_two_targets_in_one_frame():
    game = WhackAMole(800, 600, seed=8)
    first = game.target
    # Tìm trước mục tiêu kế tiếp với cùng seed để đặt tay thứ hai đúng chỗ.
    preview = WhackAMole(800, 600, seed=8)
    preview.update(first)
    joints, layers = {}, {}
    for side, (x, y) in (("r", first), ("l", preview.target)):
        layers[side] = (np.full((1, 1), 255, np.uint8), x, y)
        joints[f"elbow_{side}"] = (x - 40, y)
        joints[f"wrist_{side}"] = (x - 15, y)

    assert not game.check_hands(joints, set(), layers)
    assert game.check_hands(joints, {"l", "r"}, layers)
    assert game.score == 1 and game.target == preview.target
    assert game.check_hands(joints, {"l"}, layers)
    assert game.score == 2


def test_rotated_forearm_supplies_actual_visible_hand_to_game():
    import cv2

    from src.character.background_removal import character_mask
    from src.rigging.mask_pose import REST_JOINTS
    from src.stage.session import StageSession
    from tools.sample_drawings import draw_character

    drawing = draw_character()
    cv2.line(drawing, (355, 186), (378, 186), (5, 42, 200), 4)
    mask = character_mask(drawing)
    app = StageSession(drawing, REST_JOINTS, mask)
    app.set_mode("whack")
    app.game.radius = 2
    app.game.target = (292, 102)
    args = ({"forearm_r": -90}, REST_JOINTS["hip"], {"r"})
    hidden = mask.copy()
    hidden[180:192, 370:382] = 0
    app.update_mask(hidden)
    app.step(*args)
    assert app.game.score == 0
    app.update_mask(mask)
    app.step(*args)
    assert app.game.score == 1


def test_small_spawn_region_has_a_bounded_fallback():
    game = WhackAMole(80, 80, radius=30, seed=2)
    assert game.update(game.target)
    assert all(30 <= v <= 50 for v in game.target)
