"""Điều hướng giữa chọn nhân vật, tách nền và chỉnh khớp."""

import numpy as np

from src.character.project import Project, prepare_drawing
from src.editor import character_input, joint_editor, mask_editor


def edit_character(screen, project=None, mask_first=True, photo=False):
    """Quay lại từ sân khấu giữ nguyên ảnh nguồn, mặt nạ và khớp đã kéo."""
    draft = None
    while True:
        if project is None:
            original, filtered, origin = character_input.choose_character(
                screen, photo=photo, start=draft is None, previous=draft
            )
            if origin == "saved":
                project = original
                mask_first = False
            else:
                project = Project(prepare_drawing(original, filtered), origin)
                mask_first = True
        prepared = project.prepared
        if mask_first:
            before = prepared.mask.copy()
            mask = mask_editor.run_mask_screen(
                screen,
                prepared.drawing,
                prepared.mask,
                prepared.bounds,
                prepared.cleaned if prepared.photo else None,
                mask_note=prepared.mask_note,
            )
            prepared.mask_note = ""
            if mask is None:
                draft = prepared.original if project.origin == "draw" else None
                project = None
                continue
            if project.estimate is None or not np.array_equal(before, mask):
                prepared.mask = mask
                joint_editor.show_detection(screen)
                project.detect()
        result = joint_editor.run_joint_screen(
            screen, prepared.drawing, prepared.mask, project.joints, project.estimate
        )
        if result is not None:
            project.joints = result
            return project
        mask_first = True
