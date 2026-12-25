"""Chuẩn bị nhân vật và giữ các chỉnh sửa khi chuyển giữa trình sửa và sân khấu."""

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from src.character.image_io import load_image
from src.character.mochi import MOCHI_JOINTS, mochi
from src.character.preparation import PreparedImage, prepare_image
from src.rendering.scenery import DEFAULT_SCENE, CustomBackground
from src.rigging.image_pose import JointEstimate, estimate_joints
from src.rigging.skeleton import BONE_TABLE


@dataclass
class Project:
    prepared: PreparedImage
    origin: str
    estimate: JointEstimate | None = None
    joints: dict | None = None
    scene: str | CustomBackground = DEFAULT_SCENE
    mode: str | None = None
    source: str | None = None
    motion_video: Path | None = None
    backgrounds: list[CustomBackground] = field(default_factory=list)
    preset: str = "auto"
    speed: float = 1.0
    # uint8 (h, w) cùng tọa độ với mặt nạ. 0 cho phép tự cắt lại khi kéo khớp.
    part_edits: np.ndarray | None = None

    def detect(self):
        if self.part_edits is not None:
            self.part_edits[self.prepared.mask == 0] = 0
        # Sau khi sửa mặt nạ, giữ các điểm đã kéo nếu chúng vẫn nằm trên nhân vật.
        edits = {}
        if self.estimate is not None and self.joints is not None:
            for name, (x, y) in self.joints.items():
                if (x, y) != tuple(self.estimate.joints[name]) and self.prepared.mask[int(y), int(x)]:
                    edits[name] = (x, y)
        if self.origin == "sample":
            self.estimate = JointEstimate(dict(MOCHI_JOINTS), "Mochi", "Khớp của nhân vật mẫu")
        else:
            self.estimate = estimate_joints(self.prepared.drawing, self.prepared.mask)
            if self.prepared.source_alpha is not None:
                # Hai đầu có thể nằm trên người nhưng trục xương đi qua nền
                # khi người xoay nghiêng hoặc hai chi bị che khuất.
                check = list(self.estimate.uncertain)
                joints = self.estimate.joints
                for _, a, b, *_ in BONE_TABLE:
                    xx, yy = np.linspace(joints[a], joints[b], 11).astype(int).T
                    if np.count_nonzero(self.prepared.mask[yy, xx] >= 96) < 8:
                        check.extend((a, b))
                self.estimate.uncertain = tuple(dict.fromkeys(check))
        self.joints = self.estimate.joints.copy()
        self.joints.update(edits)


def prepare_drawing(original, photo, *, auto_subject=True):
    item = prepare_image(original, photo=photo, auto_subject=auto_subject)
    if item.drawing.shape[2] == 4 and not np.any(item.drawing[..., 3]):
        raise ValueError("Ảnh trong suốt hoàn toàn. Hãy chọn ảnh có nhân vật.")
    return item


def open_character(path=None, *, photo=False, auto=False):
    sample = not path
    prepared = prepare_drawing(mochi() if sample else load_image(path), photo)
    if auto and prepared.mask_note:
        print(prepared.mask_note)
    if auto and not np.any(prepared.mask):
        raise ValueError("Mặt nạ trống. Kiểm tra ảnh hoặc mở trình sửa mặt nạ.")
    project = Project(prepared, "sample" if sample else "file")
    if auto or sample:
        project.detect()
    return project
