"""Tạo minh họa vector của SketchMotion. Chỉ cần resvg-py khi dựng lại PNG."""

import resvg_py

from src.paths import BACKGROUNDS, GAME_SPRITES, MOCHI_IMAGE, MOCHI_LAYERS, UI
from tools.art.mochi import character_layers, place
from tools.art.sketchbook import LOGO, cover, landscape
from tools.art.ui_icons import PATHS, icon_svg


def render(path, width, height, art, scale=1):
    root = (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{width}" height="{height}" viewBox="0 0 {width} {height}">{art}</svg>'
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(resvg_py.svg_to_bytes(svg_string=root, width=width * scale))


def render_mochi():
    stack = character_layers()
    render(MOCHI_IMAGE, 400, 500, "".join(stack))
    atlas = "".join(place(art, 400 * i, 0) for i, art in enumerate(stack))
    render(MOCHI_LAYERS, 400 * len(stack), 500, atlas)


def main():
    for name, path in PATHS.items():
        render(UI / "icons" / f"{name}.png", 24, 24, icon_svg(path), 3)
    render(UI / "cover.png", 644, 567, cover(), 2)
    render(UI / "mark.png", 52, 46, LOGO, 3)
    render(
        UI / "underline.png",
        223,
        16,
        """
      <path d="M1 11Q97 -5 215 5Q227 6 219 9Q114 4 3 15Z M86 12Q162 6 209 12Q181 10 86 14Z" fill="#eb4e2b"/>
    """,
        3,
    )
    render_mochi()
    for scene in ("galaxy", "valley", "sunset"):
        render(BACKGROUNDS / f"{scene}.png", 800, 600, landscape(scene))
    render(
        GAME_SPRITES["mole"],
        80,
        80,
        """
    <circle cx="40" cy="40" r="38" fill="#fff" opacity=".65"/>
    <circle cx="40" cy="40" r="33" fill="#ffcd5d" stroke="#fff" stroke-width="3"/>
    <g stroke="#472d21" stroke-width="3">
      <circle cx="24" cy="27" r="7" fill="#ffb8ad"/>
      <circle cx="56" cy="27" r="7" fill="#ffb8ad"/>
      <rect x="16" y="21" width="48" height="41" rx="21" fill="#a46044"/>
      <path d="M14 57Q40 51 66 57Q65 65 40 66Q15 65 14 57" fill="#56374c"/>
      <ellipse cx="40" cy="46" rx="16" ry="10" fill="#ffe7b2" stroke="none"/>
      <path d="M35 44Q40 53 45 44" fill="none" stroke-linecap="round" stroke-width="2"/>
      <ellipse cx="40" cy="41" rx="6" ry="4" fill="#ff9997" stroke-width="2"/>
      <path d="M31 34v4M49 34v4" fill="none" stroke-linecap="round" stroke-width="4"/>
      <ellipse cx="24" cy="56" rx="6" ry="4.5" fill="#ffd09c" stroke-width="2"/>
      <ellipse cx="56" cy="56" rx="6" ry="4.5" fill="#ffd09c" stroke-width="2"/>
    </g>""",
        2,
    )
    for name, fill, band in (("box", "#ffa13a", "#ffe36a"), ("hit", "#c93427", "#ff9a82")):
        render(
            GAME_SPRITES[name],
            60,
            60,
            f"""
        <rect x="1.5" y="1.5" width="57" height="57" rx="9" fill="{fill}" stroke="#462d20" stroke-width="3"/>
        <rect x="5" y="5" width="50" height="47" rx="6" fill="none" stroke="{band}" stroke-width="3"/>
        <path d="M12 12L48 48M12 48L48 12" stroke="#9c4841" opacity=".6" stroke-width="9" stroke-linecap="round"/>
        <path d="M12 11L48 46M12 46L48 11" stroke="{band}" stroke-width="7" stroke-linecap="round"/>
        <circle cx="30" cy="29" r="10" fill="{fill}" stroke="#fff0ca" stroke-width="2.5"/>
        <path d="M30 24V30M30 34V34.1" stroke="#fff" stroke-width="3" stroke-linecap="round"/>""",
            2,
        )


if __name__ == "__main__":
    main()
