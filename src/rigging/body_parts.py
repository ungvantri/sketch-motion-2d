"""Cắt RGBA thành các ảnh con BGRA cho OpenCV, giữ cả nét nằm ngoài vùng xương."""

from functools import cached_property

import cv2
import numpy as np

from src.rendering.relief import Relief
from src.rigging.part_masks import body_regions, cover_joints, joint_overlap


class Part:
    """Ảnh BGRA, góc trên trái trên ảnh làm việc và điểm neo cục bộ."""

    def __init__(self, image, origin, anchor):
        self.image = image
        # Nhân cả ba kênh màu với alpha một lần. Thứ tự BGR được giữ nguyên.
        self.premultiplied = cv2.cvtColor(image, cv2.COLOR_RGBA2mRGBA)
        self.origin = origin
        self.anchor = anchor

    @cached_property
    def relief(self):
        return Relief(self.image)


def _nearest(bones, rest, x, y):
    """Tìm đoạn xương gần nhất, giới hạn phép chiếu giữa hai đầu khớp."""
    best = np.full(len(x), np.inf)
    index = np.zeros(len(x), np.uint8)
    for i, bone in bones:
        a, b = rest[bone["start"]], rest[bone["end"]]
        dx, dy = x - a[0], y - a[1]
        vx, vy = b - a
        t = np.clip((dx * vx + dy * vy) / max(vx * vx + vy * vy, 1e-9), 0, 1)
        distance = np.hypot(dx - t * vx, dy - t * vy)
        closer = distance < best
        index[closer] = i
        np.minimum(best, distance, out=best)
    return index, best


def cut_parts(rgba, skeleton, overlap=3, feather=2):
    """Chia vùng trước, sau đó đệm phía thân và chồng lớp tại khuỷu, gối."""
    rest, bones = skeleton.rest, skeleton.bones
    alpha = rgba[..., 3]
    y, x = np.nonzero(alpha)
    index = {bone["name"]: i for i, bone in enumerate(bones)}
    arm_bones = [(i, b) for i, b in enumerate(bones) if "arm" in b["name"]]
    leg_bones = [
        (i, b) for i, b in enumerate(bones) if b["name"].startswith(("thigh", "shin"))
    ]
    arm, arm_distance = _nearest(arm_bones, rest, x, y)
    leg, leg_distance = _nearest(leg_bones, rest, x, y)
    head, arms, legs, edges = body_regions(rgba, rest, x, y, arm_distance, leg_distance)
    owner = np.full_like(alpha, index["torso"])
    owner[y[head], x[head]] = index["head"]
    owner[y[arms], x[arms]] = arm[arms]
    owner[y[legs], x[legs]] = leg[legs]
    layers = [np.where(owner == i, alpha, 0) for i in range(len(bones))]
    clearance = cv2.distanceTransform(alpha, cv2.DIST_L2, 5)
    for i, bone in enumerate(bones):
        if not bone["name"].startswith(("forearm", "shin")):
            continue
        parent = index[bone["parent"]]
        center = rest[bone["start"]]
        cx, cy = np.rint(center).astype(int)
        radius = min(
            bone["thickness"] / 2 + overlap,
            0.4 * min(bone["length"], bones[parent]["length"]),
        )
        # Giới hạn phần chồng theo độ dày thật để cẳng tay mảnh không nhô
        # thành hai đầu vuông khi hai đoạn xương gập sát nhau.
        if 0 <= cy < alpha.shape[0] and 0 <= cx < alpha.shape[1]:
            radius = min(radius, clearance[cy, cx] + 0.5)
        cap = joint_overlap(alpha, center, radius, feather)
        for dst, src in ((i, parent), (parent, i)):
            cv2.copyTo(cap, ((owner == src) & (cap > 0)).astype(np.uint8), layers[dst])

    bgra = cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA)
    shirt = cover_joints(bgra, layers[index["torso"]], rest, edges, x, y, head, arms, legs)
    parts = {}
    for bone, layer in zip(bones, layers):
        x, y, width, height = cv2.boundingRect(layer)
        if not width:
            continue
        area = np.s_[y : y + height, x : x + width]
        source = shirt if bone["name"] == "torso" else bgra
        crop = source[area].copy()
        crop[..., 3] = layer[area]
        anchor = rest[bone["start"]] - (x, y)
        parts[bone["name"]] = Part(crop, (x, y), tuple(anchor))
    return parts
