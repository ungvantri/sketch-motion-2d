"""Kiểm tra va chạm theo mặt nạ nhân vật khi đứng yên và di chuyển."""

from src.motion.mouse import MouseSource
from src.rendering.compositor import character_bbox
from src.rigging.mask_pose import REST_JOINTS
from src.stage.session import StageSession
from tools.sample_drawings import draw_character


def test_kt08_gap_and_hit_on_same_frame_then_dodge_once():
    app = StageSession(draw_character(), REST_JOINTS)
    app.set_mode("obstacle")
    app.frame_no = 1
    game = app.game
    game.size = 4
    for x in (198, 175):
        game.spawn(x)
        game.obstacles[-1]["y"] = 395
    app.step({}, REST_JOINTS["hip"], set())
    assert app.last_box == character_bbox(app.last_alpha)
    assert not app.last_alpha[400:404, 198:202].any()
    assert game.hits == 1
    for _ in range(15):
        app.step({}, REST_JOINTS["hip"], set())
    assert (game.hits, game.score) == (1, 1)


def test_mouse_shift_leaves_previous_collision_position():
    app = StageSession(draw_character(), REST_JOINTS)
    app.set_mode("obstacle")
    src = MouseSource(app)
    app.step(*src.get(app, 0, None, {}))
    app.game.obstacles.clear()
    left = app.last_box[0]
    for i in range(20):
        app.step(*src.get(app, i / 30, None, {"right": True}))
    assert app.last_box[0] == left + 160
    app.game.spawn(370)
    app.game.obstacles[0]["y"] = 570
    for _ in range(10):
        app.step(*src.get(app, 1, None, {}))
    assert (app.game.score, app.game.hits) == (1, 0)
