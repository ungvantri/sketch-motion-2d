"""KT08: dịch nhân vật sang bên để né; vùng va chạm đi theo nhân vật."""

from src.games.obstacle_course import ObstacleCourse


def run(char_box):
    game = ObstacleCourse(400, 500, speed=10, obstacle_size=60, seed=0)
    game.spawn(x=170)                       # vật cản rơi ngay giữa
    for _ in range(60):
        game.update(char_box)
    return game


def test_stay_in_the_middle_gets_hit():
    game = run((150, 300, 100, 150))        # nhân vật đứng ngay dưới vật cản
    assert game.hits == 1 and game.score == 0


def test_dodge_sideways_scores():
    game = run((20, 300, 100, 150))         # nhân vật đã dịch sang trái
    assert game.hits == 0 and game.score == 1
