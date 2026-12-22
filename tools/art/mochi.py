"""Lớp vẽ của mèo Mochi. Tất cả tọa độ tính bằng pixel, gốc mỗi chi đặt tại khớp."""

from src.character.mochi import MOCHI_JOINTS
from src.rendering.compositor import DRAW_ORDER

INK = "#222622"
RED = "#eb4e2b"
MILK = "#fffbef"
OCHRE = "#ffad40"
DENIM = "#265455"


def place(art, x, y, scale=1, angle=0):
    return f'<g transform="translate({x} {y}) rotate({angle}) scale({scale})">{art}</g>'


def ink(art, fill=MILK, width=4.2):
    return f'<g stroke="{INK}" stroke-width="{width}" fill="{fill}" stroke-linecap="round" stroke-linejoin="round">{art}</g>'


EAR = "M-94 -22 Q-103 -54 -99 -97 C-96 -111 -87 -107 -76 -101 Q-44 -83 -31 -69"
FACE = (
    EAR
    + """
 C-18 -72 -14 -71 -7 -71 L-15 -81 Q-6 -82 4 -72 L2 -82 Q12 -81 19 -69
 Q27 -69 38 -65 Q62 -85 85 -95 Q100 -103 99 -86 Q100 -48 93 -15
 C126 54 68 77 -6 77 C-73 77 -128 48 -94 -22 Z"""
)
HEAD = ink(f"""
 <path d="{FACE}"/>
 <path d="{EAR} Q-42 -34 -94 -22" fill="{OCHRE}" stroke="none"/>
 <path d="M36 -64 Q65 -88 85 -95 Q100 -103 99 -86 Q100 -48 93 -15
 C67 -10 38 -26 36 -64Z" fill="{INK}" stroke="none"/>
 <path d="M-85 -55 Q-87 -69 -86 -85 L-60 -67Z" fill="#fa8053" stroke="none"/>
 <path d="M65 -62 L87 -78 L86 -49Z" fill="#fa8053" stroke="none"/>
 <path d="{FACE}" fill="none"/>
 <path d="M-99 -28Q-78 -43 -58 -56 M-96 -18L-72 -31" fill="none" stroke-width="2.4"/>
 <path d="M-59 -25Q-51 -32 -43 -30 M31 -27Q42 -31 50 -24" fill="none" stroke-width="4"/>
 <g fill="{INK}" stroke="none">
   <ellipse cx="-43" cy="-1" rx="8.5" ry="17"/>
   <ellipse cx="40" cy="1" rx="8.5" ry="17"/>
   <path d="M-10 8Q-15 1 -2 2Q12 2 9 7L0 15Z"/>
 </g>
 <path d="M-28 23Q-15 30 0 14Q11 28 28 22Q24 51 1 52Q-23 51 -28 23Z" fill="{INK}"/>
 <path d="M-18 39Q-4 28 19 40 Q0 61 -18 39" fill="#ff8163" stroke="none"/>
 <path d="M0 8V14 M-29 20Q-30 24 -34 26 M29 18L32 24" fill="none" stroke-width="3"/>
 <g stroke="#f78258" stroke-width="4">
   <path d="M-69 16L-75 25M-60 16L-65 25M-51 16L-55 23 M59 16L55 23M69 18L65 25M78 17L74 24"/>
 </g>
 <path d="M-85 7L-119 -1 M-84 22L-122 26 M-84 34L-108 45 M84 12L118 6 M86 23L120 29 M82 34L109 45"
       stroke-width="3.1" fill="none"/>
""")
TORSO = ink(f"""
 <path d="M-45 -39Q-22 -52 4 -49Q30 -51 45 -38L49 -15Q42 -8 48 11
   Q54 22 47 27Q8 36 -46 27Q-50 24 -48 16Q-42 -1 -49 -14Z" fill="{RED}"/>
 <path d="M-46 18Q0 25 46 17 M-41 -8L-44 1M40 6L45 10" stroke-width="2.4" fill="none"/>
 <path d="M-27 -43Q0 -23 28 -43L31 -35 Q-1 -13 -29 -35Z"/>
 <path d="M-15 -17Q-9 -15 17 -19L16 -12Q5 -2 3 14L-8 14Q-5 1 5 -10L-15 -9Z" stroke="none"/>
 <path d="M-39 24L-40 27 M-34 25V28 M35 24V28 M40 23V26" stroke-width="1.8"/>
""")
UPPER = ink(f"""
 <path d="M-16 0Q-14 -20 4 -19L47 -17Q65 -11 61 5Q60 18 45 17L-1 19Q-17 17 -16 0Z" fill="{RED}"/>
 <path d="M15 -17L16 17L24 17L23 -16Z" stroke="none"/>
 <path d="M27 -16V16M6 10L11 16M2 12L6 17" stroke-width="2.3"/>
""")
FORE = ink(f"""
 <path d="M-7 -11Q1 -14 8 -13L43 -14L43 13L-3 13Q-18 8 -7 -11Z"/>
 <path d="M36 -15Q41 -20 46 -16L48 16Q45 20 36 16Z" fill="{RED}" stroke-width="3.2"/>
 <path d="M45 -15Q41 -28 49 -29Q58 -30 61 -17C84 -19 85 8 71 15Q62 21 45 14Z"/>
 <path d="M67 4Q71 2 76 2 M64 11Q68 9 74 9 M55 -15Q55 -9 51 -6" stroke-width="2.7" fill="none"/>
""")
THIGH = ink(f"""
 <path d="M-13 9L-13 54Q-9 70 4 67Q13 67 13 54L14 6Z"/>
 <path d="M-24 -24Q-30 5 -26 30 Q-10 36 20 32 L22 -24Z" fill="{DENIM}"/>
 <path d="M-25 22Q-3 28 19 24" stroke-width="2.3" fill="none"/>
""")
SHIN = ink(f"""
 <path d="M-13 -4L-13 54L13 55L13 -4"/>
 <path d="M-16 19Q0 22 16 19L14 55L-11 57Z"/>
 <path d="M-13 27Q2 29 13 26M-13 34Q2 36 13 33" stroke="{RED}" stroke-width="3.6" fill="none"/>
""")
SHOE = ink(f"""
 <path d="M-18 44L11 43Q21 56 36 56Q51 58 49 76L-21 75Q-23 59 -18 44Z" fill="{RED}"/>
 <path d="M25 56Q49 53 49 73H21Q20 63 25 56Z" stroke-width="3"/>
 <path d="M-21 71Q12 74 49 69Q53 74 49 81Q8 86 -21 82Q-24 77 -21 71Z" stroke-width="3.8"/>
 <path d="M11 47L5 52M17 52L11 57M23 55L17 60" stroke="{MILK}" stroke-width="3"/>
 <circle cx="-8" cy="57" r="5" stroke="none"/>
""")


def character_layers():
    joints = MOCHI_JOINTS
    parts = {"head": place(HEAD, 200, 143), "torso": place(TORSO, 200, 271)}
    for side, sign in [("l", -1), ("r", 1)]:
        for bone, joint, art in [
            ("upper_arm", "shoulder", UPPER),
            ("forearm", "elbow", FORE),
            ("thigh", "hip", THIGH),
            ("shin", "knee", SHIN + SHOE),
        ]:
            x, y = joints[joint + "_" + side]
            parts[bone + "_" + side] = place(f'<g transform="scale({sign} 1)">{art}</g>', x, y)
    return [parts[k] for k in DRAW_ORDER]


PENCIL = ink(
    f"""
 <path d="M-106 -12L107 -12L143 0L105 12L-106 12Q-116 9 -116 0Q-116 -12 -106 -12Z" fill="#ffbb3b"/>
 <path d="M-81 -3H100 M-81 6H101" stroke="#ae541c" stroke-width="2"/>
 <path d="M102 -12L143 0L102 12L107 5L102 0L107 -6Z" fill="#ffe9bb" stroke-width="3.4"/>
 <path d="M127 -5L143 0L126 5Z" fill="{INK}" stroke-width="2"/>
 <path d="M-106 -12H-87V12H-106Q-116 9 -116 0Q-116 -12 -106 -12Z" fill="{RED}"/>
 <path d="M-94 -13H-77V13H-94Z" fill="{MILK}" stroke-width="3"/>
 <path d="M-89 -8V7 M-83 -8V8" stroke-width="1.6"/>
""",
    width=3.7,
)


def sprint():
    """Pose d'élan du carnet. Les recouvrements sont dessinés dans l'ordre de profondeur."""
    tail = ink(f"""
    <path d="M258 335Q203 421 132 354C103 322 132 296 147 322Q181 378 244 325Z" fill="{OCHRE}"/>
    <path d="M152 367L174 348M174 376L189 353" stroke-width="8.5" fill="none"/>
    """)
    back_leg = ink(f"""
    <path d="M238 346Q189 390 166 395L107 377L107 412Q180 447 198 434Q233 418 272 380Z"/>
    <path d="M246 321L195 376Q213 410 235 413L293 362Z" fill="{DENIM}"/>
    <path d="M205 369Q222 397 245 404" fill="none" stroke-width="2.5"/>
    <path d="M151 395L140 420 M159 397L149 424" stroke="{RED}" stroke-width="4.4"/>
    """)
    front_leg = ink(f"""
    <path d="M288 364Q349 406 415 422L430 392Q371 369 329 333Z"/>
    <path d="M291 311L361 353Q350 383 331 400L266 366Z" fill="{DENIM}"/>
    <path d="M350 347Q341 374 323 392" stroke-width="2.5" fill="none"/>
    <path d="M388 377L375 406 M397 381L384 408" stroke="{RED}" stroke-width="4.2"/>
    """)
    back_arm = ink(f"""
    <path d="M242 280Q198 279 141 261L130 289Q196 324 245 318Z"/>
    <path d="M268 275Q252 265 210 272L199 317Q220 327 253 328Z" fill="{RED}"/>
    <path d="M212 273L203 317" stroke-width="3"/>
    <path d="M230 276L220 321" stroke="{MILK}" stroke-width="9"/>
    <path d="M138 259Q142 250 132 242Q123 237 119 253Q98 238 91 256Q75 278 102 288Q120 300 133 289Z"/>
    <path d="M91 258L101 265 M87 270L97 276" stroke-width="3"/>
    <path d="M139 259L129 290L137 294L148 262Z" fill="{RED}"/>
    """)
    front_arm = ink(f"""
    <path d="M345 265Q393 253 432 204L457 225Q423 284 363 302Z"/>
    <path d="M326 265L378 245Q400 266 403 299Q367 317 342 311" fill="{RED}"/>
    <path d="M361 256Q380 278 382 304" stroke="{MILK}" stroke-width="9" fill="none"/>
    <path d="M372 251Q391 275 394 301" stroke-width="2.7" fill="none"/>
    """)
    grip = ink(f"""
    <path d="M421 210Q407 188 426 185Q423 175 435 174Q441 164 451 169
             Q467 173 471 191Q474 219 453 223Z"/>
    <path d="M422 190Q427 184 440 189 M435 175Q451 179 453 187 M429 201Q423 185 441 191L456 203"
       stroke-width="3.3" fill="none"/>
    <path d="M419 206L455 224L450 234L414 215Z" fill="{RED}"/>
    """)
    return "".join(
        [
            tail,
            back_leg,
            place('<g transform="scale(-1 1)">' + SHOE + "</g>", 170, 360, 1.32, 62),
            back_arm,
            front_leg,
            place(SHOE, 347, 394, 1.42, -76),
            place(TORSO, 286, 302, 1.27, 12),
            front_arm,
            place(HEAD, 313, 167, 1.25, -9),
            place(PENCIL, 452, 191, 1, -54),
            grip,
        ]
    )
