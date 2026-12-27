"""Chọn một trong năm dáng quay bằng các điểm 2D trên ảnh xem trước."""


class FacingTracker:
    def __init__(self):
        self.angle = self.candidate = self.count = self.missing = 0

    def update(self, points):
        nose = points.get("nose")
        # Tỉ lệ trên bề ngang mặt ít bị ảnh hưởng khi người dùng nghiêng thân.
        # Khi tai bị che, dùng hai vai với ngưỡng tương ứng nhỏ hơn.
        for name, minimum, quarter, profile in (
            ("ear", 0.014, 0.28, 0.58),
            ("shoulder", 0.036, 0.12, 0.31),
        ):
            a, b = points.get(name + "_l"), points.get(name + "_r")
            if nose and a and b and abs(a[0] - b[0]) > minimum:
                shift = (nose[0] - (a[0] + b[0]) / 2) / abs(a[0] - b[0])
                break
        else:
            self.missing += 1
            self.count = 0
            if self.missing >= 8:
                self.angle = 0
            return self.angle

        self.missing = 0
        sign = 1 if shift > 0 else -1
        if self.angle * sign > 0:
            quarter *= 0.75
            if abs(self.angle) == 60:
                profile *= 0.8
        target = sign * (
            60 if abs(shift) >= profile else 35 if abs(shift) >= quarter else 0
        )
        if target != self.candidate:
            self.candidate, self.count = target, 0
        self.count += 1
        # Chỉ đếm mẫu mới. Qua từng góc để tránh lật trái sang phải tức thì.
        if self.count >= 3:
            if self.angle * target < 0 or not target:
                self.angle = (
                    (35 if self.angle > 0 else -35) if abs(self.angle) == 60 else 0
                )
            else:
                self.angle = sign * 35 if not self.angle else target
        return self.angle
