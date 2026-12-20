"""Minh họa bìa và phông nền, xuất một lần cùng các tài nguyên khác."""

import math
import random

from tools.art.mochi import INK, RED, place, sprint

LOGO = f"""
<g transform="translate(3,6) skewX(-10)" fill="{RED}">
 <path d="M6 1H12V33H6Z M-1 6H2V28H-1Z"/>
 <path d="M16 0H48V34H16Z M27 8V26L41 17Z" fill-rule="evenodd"/>
</g>"""


def cover():
    """Kẹp bản phác vào hai lớp giấy. Vùng ảnh hiển thị 644 × 567 px."""
    rng = random.Random(12)
    art = ""
    # Xếp hai tờ giấy lệch nhau và để lộ chút bóng dưới mép.
    for angle, offset, color in [(2.5, 4, "#f5f1e9"), (-3.5, 0, "#fffef8")]:
        art += f'<g transform="translate({offset} 0) rotate({angle} 320 281)">'
        for i in range(14):
            art += f'<rect x="{46 - i / 2}" y="{42 - i / 2}" width="{552 + i}" height="{489 + i}" fill="#503914" opacity=".005"/>'
        art += f'<path d="M44 35H597V524H44Z" fill="{color}" stroke="#ddd8ca"/>'
        if offset:
            art += "</g>"
    # Lưới kẻ ô mảnh dưới nét vẽ.
    grid = "".join(f"M{x} 36V523" for x in range(61, 597, 19)) + "".join(
        f"M45 {y}H596" for y in range(48, 524, 19)
    )
    art += f'<path d="{grid}" stroke="#cedcd8" stroke-width=".77" opacity=".65"/>'
    # Các vệt chì, nếp gấp và nét ghi chú ở lề.
    art += f"""
    <g fill="none" stroke="{INK}" stroke-linecap="round" stroke-linejoin="round">
    <path stroke-width="3.3" d="M81 267Q118 274 168 273 M124 258L153 263 M97 285L135 286
        M80 321L106 318 M146 222L176 233M156 205L183 222 M132 242L157 245M521 211L546 196M528 227L561 224M523 243L543 250"/>
    <path stroke-width="2.6" d="M517 281Q559 305 510 322C467 334 475 298 500 308Q512 318 470 350 M471 340L468 353L483 351"/>
    <path stroke-width="2.3" d="M130 434L171 424 M145 445L190 430M84 158L126 148"/>
    <path stroke-width="3.1" stroke="{RED}" d="M216 77L199 54M208 93L188 83 M534 106L555 86 M538 120L565 119"/>
    <path stroke-width="3" d="M123 180C130 148 196 136 224 175 M221 156L227 178L205 172"/>
    </g>"""
    # Nét chữ ký "Mochi" vẽ tay.
    art += place(
        f"""
    <g stroke="{INK}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round" fill="none">
     <path d="M0 32L9 0Q11 -3 15 23Q18 22 31 2Q32 6 30 31
     M43 13C31 13 31 35 42 31C54 26 53 11 43 13Q47 20 57 14
     M68 16C68 8 56 15 55 25Q54 36 69 28
     M72 32L81 -2M75 24C101 -8 80 36 94 30M101 14Q96 32 104 31M104 4L105 3"/>
     <path d="M4 41Q66 35 109 41 M64 45L91 45" stroke="{RED}" stroke-width="2.2"/>
    </g>""",
        73,
        93,
        1.02,
        -12,
    )
    # Bóng chì dưới giày.
    d = ""
    for i in range(42):
        y = 476 + rng.gauss(0, 3.9)
        x = rng.uniform(170, 401)
        d += f"M{x:.1f} {y:.1f}l{rng.uniform(11, 87):.1f} {rng.uniform(-4, 1):.1f}"
    art += f'<path d="{d}" fill="none" stroke="{INK}" stroke-linecap="round" stroke-width="1.6" opacity=".57"/>'
    art += place(sprint(), 69, 47, 0.89, 0)
    art += "</g>"
    # Đoạn băng dính có mép xé răng cưa.
    tape = "M0 0H155" + "".join(f"L{155 + rng.randrange(-3, 4)} {y}" for y in range(2, 37, 2))
    tape += "L0 37" + "".join(f"L{rng.randrange(-3, 4)} {y}" for y in range(36, 0, -2)) + "Z"
    art += place(f'<path d="{tape}" fill="#e8cd8c" opacity=".76"/>', 233, 23, 1, -5)
    return art


def landscape(scene):
    """Ba bảng màu cùng bố cục để làm rõ nhân vật ở tiền cảnh."""
    night = scene == "galaxy"
    sky, sun, ridge, mid, near, field, grass = {
        "galaxy": ("#183838", "#ffe0a3", "#285451", "#356962", "#112f30", "#578779", "#b4b874"),
        "valley": ("#c0ded8", "#fff8dc", "#8db6a5", "#629484", "#2e6559", "#b4ca78", "#648457"),
        "sunset": ("#ffd391", "#fff4c7", "#ef9d59", "#d96e45", "#873e32", "#edba72", "#b97842"),
    }[scene]
    rng = random.Random(26)
    art = f'<rect width="800" height="600" fill="{sky}"/>'
    art += f'<circle cx="635" cy="116" r="66" fill="{sun}"/>'
    if night:
        for _ in range(105):
            x, y = rng.randint(0, 800), rng.randint(0, 350)
            if math.hypot(x - 635, y - 116) > 73:
                art += f'<circle cx="{x}" cy="{y}" r="{rng.choice([0.8, 1, 1.4, 2])}" fill="#fff0cc" opacity=".75"/>'
        art += f'<g fill="{sky}" opacity=".11"><circle cx="612" cy="101" r="14"/><circle cx="632" cy="84" r="6"/><circle cx="657" cy="154" r="9"/></g>'
        art += '<path d="M87 165L239 78L95 164Z M164 158L311 72L175 156Z" fill="#fce8b1"/>'
    else:
        art += f'<path d="M108 121Q125 116 138 131Q142 120 159 118 M166 91Q177 88 185 98Q190 88 197 89 M194 144Q204 141 216 153Q221 146 234 145" stroke="{near}" fill="none" stroke-width="3"/>'
    for x, y, scale in [(43, 213, 0.99), (225, 163, 0.42), (525, 195, 0.61), (724, 128, 0.85)]:
        art += place(
            f"""<path d="M-95 8Q-74 -1 -55 0C-42 -19 -24 -28 -8 -21Q9 -52 45 -33Q72 -23 71 -8Q109 -9 120 4L145 6L142 9Z M-20 19L81 16L115 19Z" fill="{mid if night else "#fffdf1"}" opacity=".87"/>""",
            x,
            y,
            scale,
        )
    art += f"""
    <path fill="{ridge}" d="M0 258Q80 230 140 262L385 368Q484 356 588 299Q733 213 800 225V600H0Z"/>
    <path fill="{mid}" d="M0 330Q124 289 212 340T443 394Q521 345 635 337T800 293V600H0Z"/>
    <path fill="{near}" d="M0 410Q124 363 281 456T560 454Q666 389 800 424V600H0Z"/>
    """
    for x in list(range(-10, 241, 12)) + list(range(572, 828, 13)):
        y = int(416 + 0.0009 * (min(x, 800 - x)) ** 2)
        h = 0.65 + rng.random() * 0.80 - min(x, 800 - x) * 0.002
        art += place(
            f'<path fill="{near}" d="M0 -85L-17 -49L-10 -50L-25 -20L-15 -21L-30 7L-4 4V38H4V1L28 5L16 -20L24 -18L10 -51L16 -49Z"/>',
            x,
            y,
            h,
        )
    art += f'<path fill="{field}" d="M0 506Q315 454 800 513V600H0Z"/>'
    for _ in range(110):
        x, y = rng.randrange(800), rng.randrange(517, 608)
        art += place(
            f'<path d="M-9 -4L0 0L-4 -9L4 -3L9 -8L4 2Z" fill="{grass}" opacity=".68"/>',
            x,
            y,
            rng.uniform(0.26, 0.89),
        )
    return art
