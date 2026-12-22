"""Điều khiển tay bằng chuột và dịch hông bằng phím mũi tên."""

from src.motion.kinematics import two_bone_ik

ARMS_DOWN = {"upper_arm_r": 90, "forearm_r": 90, "upper_arm_l": 90, "forearm_l": 90}


def reach_angles(app, side, target, root):
    """Góc hai xương của tay 'side' để cổ tay chạm 'target' (dùng động học nghịch)."""
    if app.view.enabled:
        target = app.camera(root).unproject(target, f"wrist_{side}")
    up, fo = two_bone_ik(
        app.shoulder(side, root),
        target,
        app.bone_len(f"upper_arm_{side}"),
        app.bone_len(f"forearm_{side}"),
        side,
    )
    return {f"upper_arm_{side}": up, f"forearm_{side}": fo}


class MouseSource:
    """Chuột điều khiển cổ tay (tay gần chuột hơn), phím mũi tên trái/phải dịch nhân vật."""

    name = "chuột + phím mũi tên"

    def __init__(self, app):
        self.x = app.root0[0]

    def get(self, app, t, mouse, keys):
        self.x += 8 * (keys.get("right", 0) - keys.get("left", 0))
        self.x = app.clamp_x(self.x)
        root = (self.x, app.root0[1])
        angles, valid = dict(ARMS_DOWN), set()
        if app.mode != "obstacle" and mouse is not None:
            side = "l" if mouse[0] < root[0] else "r"
            angles.update(reach_angles(app, side, mouse, root))
            valid = {side}
        return angles, root, valid
