"""Điều hướng giữa chọn nhân vật, tách nền và chỉnh khớp."""

import numpy as np

from src.character.project import Project, prepare_drawing
from src.editor import character_input, joint_editor, mask_editor


def edit_character(screen, project=None, mask_first=True, photo=False):
    """Quay lại từ sân khấu giữ nguyên ảnh nguồn, mặt nạ và khớp đã kéo."""
    draft = None
    pending = False
    while True:
        if project is None:
            original, filtered, origin = character_input.choose_character(
                screen, photo=photo, start=draft is None, previous=draft
            )
            if origin == "saved":
                project = original
                mask_first = False
            else:
                item = mask_editor.process_image(screen, prepare_drawing, original, filtered)
                project = Project(item, origin)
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
                prepared=prepared,
                pending=pending,
            )
            prepared.mask_note = ""
            if mask is None:
                draft = prepared.original if project.origin == "draw" else None
                pending = False
                project = None
                continue
            changed = not np.array_equal(before, mask)
            pending |= changed
            if project.estimate is None or changed:
                prepared.mask = mask
                joint_editor.show_detection(screen)
                project.detect()
        if project.part_edits is None:
            project.part_edits = np.zeros_like(prepared.mask)
        previous = project.joints.copy()
        cuts = project.part_edits.copy()
        result = joint_editor.run_joint_screen(
            screen, prepared.drawing, prepared.mask, project.joints, project.estimate,
            part_edits=project.part_edits, pending=pending,
        )
        if result is not None:
            project.joints = result
            return project
        pending |= previous != project.joints or not np.array_equal(cuts, project.part_edits)
        mask_first = True
