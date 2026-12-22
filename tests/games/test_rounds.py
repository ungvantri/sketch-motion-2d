"""Nhịp độ, thưởng và kết thúc lượt của hai trò chơi."""

from src.games.obstacle_course import ObstacleCourse
from src.games.whack_a_mole import WhackAMole


def test_streak_bonus_gold_timeout_and_round_end():
    game = WhackAMole(800, 600, seed=1)
    for _ in range(4):
        assert game.update(game.target)
    assert game.golden and game.score == 6
    assert game.update(game.target)
    assert game.score == 12 and game.best_streak == 5
    lifetime = game.lifetime
    for _ in range(lifetime):
        game.advance({}, set(), {})
    assert game.streak == 0 and game.misses == 1 and game.multiplier == 1
    assert game.best_streak == 5
    for _ in range(game.ROUND_FRAMES - lifetime):
        game.advance({}, set(), {})
    assert game.finished and game.remaining == 0
    assert not game.update(game.target) and game.score == 12


def test_warning_matches_next_lane_and_speeds_up():
    game = ObstacleCourse(800, 600, speed=5, seed=3)
    game.advance(1, None, None)
    assert game.next_spawn == 51 and game.speed == 5
    game.advance(30, (340, 200, 120, 350), None)
    assert game.warning == (370, False)
    game.score = 10
    game.advance(51, None, None)
    assert game.level == 3 and game.speed == 7 and game.next_spawn == 93
    assert game.warning is None and game.obstacles[-1]["x"] == 370
    game.spawn_count = 4
    game.advance(72, None, None)
    assert game.warning[1]
    game.advance(93, None, None)
    assert game.obstacles[-1]["shield"]


def test_shield_grace_and_final_life():
    game = ObstacleCourse(800, 600, speed=5)
    box = (220, 300, 100, 120)

    def touch(shield=False):
        game.spawn(225, shield=shield)
        game.obstacles[-1]["y"] = 300
        game.update(box)

    touch(True)
    assert game.shield and game.score == game.hits == 0
    touch()
    assert not game.shield and game.lives == 3 and game.feedback[0] == "blocked"
    touch()
    assert game.lives == 3
    for remaining in (2, 1, 0):
        for _ in range(27):
            game.update(box)
        touch()
        assert game.lives == remaining
    assert game.finished and game.score == 0
    game.advance(1, box, None)
    assert game.hits == 3 and game.score == 0


def test_missing_a_shield_does_not_score_and_dodging_25_finishes():
    game = ObstacleCourse(800, 600)
    game.score = game.GOAL - 1
    box = (220, 300, 100, 120)
    for shield in (True, False):
        game.spawn(20, shield=shield)
        game.obstacles[-1]["y"] = 420
        game.update(box)
        assert game.finished is not shield
    assert game.score == 25 and game.lives == 3


def test_next_target_stays_near_shoulders_at_both_edges():
    import math

    for x in (60, 740):
        game = WhackAMole.within_reach(800, 600, (350, 300), (450, 300), 95, seed=0)
        shoulders = {"shoulder_l": (x - 49, 300), "shoulder_r": (x + 49, 300)}
        for _ in range(25):
            game.age = game.lifetime - 1
            game.advance(shoulders, set(), {})
            assert 40 <= game.target[0] <= 760
            assert min(math.dist(game.target, p) for p in shoulders.values()) <= 95


def test_small_reach_and_wide_shoulders_do_not_break_target_selection():
    game = WhackAMole.within_reach(800, 600, (40, 220), (760, 220), 10, seed=5)
    assert 40 <= game.target[0] <= 760
    assert game.update(game.target)
