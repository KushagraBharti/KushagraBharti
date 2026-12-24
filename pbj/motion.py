"""Character animation in seconds, compiled to standalone SVG styles.

The long axis carries the sandwich across the words. A second transform draws
its arc in the air. Separating the two lets it float at the top of a jump
without losing forward speed. The eyes lead each turn and the clothing follows.
"""

import re
from functools import partial

import mochi
from mochi import CX, CY, TEXT_X, n

# Quadratic motion against gravity on the way up, and with it on the way down.
UP = "cubic-bezier(.333,.667,.667,1)"
DOWN = "cubic-bezier(.333,0,.667,.333)"
EASE = "cubic-bezier(.4,0,.35,1)"
GLIDE = "cubic-bezier(.34,0,.58,1)"
RELEASE = "cubic-bezier(.22,.78,.36,1)"
LAUNCH = "cubic-bezier(.34,.025,.64,.94)"
SCALE = 0.65
HOME = {"peek": 2.74, "write": 2.43, "bounce": 2.14, "drift": 2.75, "sleep": 0}

BASE = """
text{font-family:HG,ui-sans-serif,system-ui,sans-serif;letter-spacing:-.01em}
.hop{transform-origin:660px 127px}
.breathe{transform-origin:660px 158px}
.blink,.pop,.shadow{transform-box:fill-box;transform-origin:center}
.tail{transform-origin:0 0}
.pencil{transform-origin:726.64px 140.97px}
.hat{transform-origin:651px 89px}
.jam{transform-origin:21px -18px}
.glass,.pop{opacity:0}
"""
QUIET = """
@media (prefers-reduced-motion:reduce) {
 *{animation:none!important}
 .z{opacity:.7}.z1{transform:translate(12px,-22px)}.z2{transform:translate(24px,-44px)}
}
"""


def pose(x=0, y=0, turn=0, sx=1, sy=None, alpha=None):
    sy = sx if sy is None else sy
    value = f"translate({n(x)}px,{n(y)}px) rotate({n(turn)}deg) scale({n(sx)},{n(sy)})"
    return value if alpha is None else f"{value};opacity:{n(alpha)}"


def lift(y, angle=0, scale=SCALE, squash=1, *, clearance=0):
    return pose(0, max(y, clearance) - CY, angle, scale / squash, scale * squash)


def sec(t):
    return f"{t:.4f}".rstrip("0").rstrip(".")


class Score:
    def __init__(self):
        self.properties = {}
        self.rules = []

    def cue(self, part, name, duration, frames, delay=0, loop=False, ease=EASE):
        """Each frame gives seconds, transform and optional outgoing timing."""
        tag = "infinite" if loop else "both"
        tracks = self.properties.setdefault(part, [])
        tracks.append(f"{name} {sec(duration)}s {sec(delay)}s {tag} {ease}")
        keys = []
        previous = -1
        for at, value, *curve in frames:
            assert previous < at <= duration + 1e-6, (part, at, duration, previous)
            previous = at
            prop = f";animation-timing-function:{curve[0]}" if curve else ""
            keys.append(f"{sec(100 * at / duration)}%{{transform:{value}{prop}}}")
        self.rules.append("@keyframes " + name + "{" + "".join(keys) + "}")

    def css(self):
        rules = [
            f".{part}{{animation:{','.join(values)}}}" for part, values in self.properties.items()
        ]
        return "\n".join(rules + self.rules)


def centers(text, size):
    x = TEXT_X
    for ch in text:
        width = (mochi.wide(ch) - 0.04) * size
        yield x + width * 0.5
        x += width


def examine(score, xs, y, place):
    """The same timing drives the lens, enlarged letters and the little detective."""
    left, right = xs[0] + 2, xs[-1] + 4
    width = right - left
    travel = [
        (0, 0, EASE),
        (0.20, 0, GLIDE),
        (1.54, width, EASE),
        (1.63, width, EASE),
        (1.79, width - min(23, width * 0.18), GLIDE),
        (1.99, width, GLIDE),
        (2.08, width, LAUNCH),
    ]
    for part, name, factor in (("lens", "sweep", 1), ("mag", "mag", -1.5)):
        score.cue(part, name, 2.08, [(t, pose(dx * factor), c) for t, dx, c in travel])
    score.rules.append(f".glass{{transform-origin:{n(left)}px {n(y)}px}}")
    score.cue(
        "glass",
        "glass",
        2.21,
        [
            (0, pose(sx=0.71, alpha=0), RELEASE),
            (0.22, pose(sx=1.04, alpha=1)),
            (0.38, pose(alpha=1)),
            (1.99, pose(alpha=1)),
            (2.21, pose(sx=0.74, alpha=0)),
        ],
    )
    across = [(t, pose(left + 58 + dx - CX), curve) for t, dx, curve in travel]
    body = [
        (0, place(y - 42, -7)),
        (0.18, place(y - 39, -11, 0.65, 0.96)),
        (0.61, place(y - 45, 4)),
        (1.12, place(y - 43, 3)),
        (1.53, place(y - 45, -5)),
        (1.78, place(y - 38, -12)),
        (1.98, place(y - 44, -5)),
        (2.08, place(y - 39, 0, 0.67, 0.92), UP),
    ]
    return across, body


def cross_name(score, kind, xs, y, name, place):
    """Time the ink from the tip of the pencil or from the hop over each glyph."""
    start, stop = {"write": (0.18, 1.63), "bounce": (0.12, 1.40), "drift": (0.21, 1.83)}[kind]
    left, right = xs[0] - 6, xs[-1] + 16
    offset = 57 if kind == "write" else 0
    left += offset
    right += offset

    # Short cubic ease at the beginning and end, with constant speed in between.
    def when(center):
        frac = (center + offset - left) / (right - left)
        if frac < 0.1:
            frac = (0.1 * frac) ** 0.5
        elif frac > 0.9:
            frac = 1 - (0.1 * (1 - frac)) ** 0.5
        return start + (0.1 + 0.8 * frac) * (stop - start)

    times = iter(when(x) for x in xs)
    name = re.sub(
        r"animation-delay:[.0-9]+s", lambda _: f"animation-delay:{sec(next(times))}s", name
    )
    across = [
        (0, pose(left - CX)),
        (start, pose(left - CX), "cubic-bezier(.333,0,.667,.62)"),
        (start + 0.18 * (stop - start), pose(left + 0.1 * (right - left) - CX), "linear"),
        (
            start + 0.82 * (stop - start),
            pose(right - 0.1 * (right - left) - CX),
            "cubic-bezier(.333,.38,.667,1)",
        ),
        (stop, pose(right - CX)),
    ]
    if kind == "write":
        body = [(0, place(y - 34, -4)), (0.18, place(y - 31, 0))]
        for i in range(1, 13):
            body.append(
                (
                    start + i * (stop - start) / 12,
                    place(y - (42 if i % 2 else 31), 2 if i % 2 else -1),
                )
            )
        body.extend([(1.72, place(y - 39, -4)), (1.80, place(y - 30, 2, 0.67, 0.91), UP)])
        across.append((1.80, pose(right - 4 - CX), LAUNCH))
    elif kind == "bounce":
        body = [(0, place(y - 10, -5)), (0.12, place(y - 3, 0, 0.65, 0.89), UP)]
        for index in range(4):
            t = 0.12 + index * 0.32
            body.extend(
                [
                    (
                        t + 0.135,
                        place(y - (33, 37, 31, 34)[index], (6, -4, 5, -3)[index], 0.65, 1.015),
                        DOWN,
                    ),
                    (t + 0.273, place(y - 6, 3, 0.65, 1.03)),
                    (t + 0.32, place(y - 3, 0, 0.65, 0.9), UP),
                ]
            )
        across[-1] = (stop, pose(right - CX), LAUNCH)
    else:
        body = [
            (0, place(y - 6, -7)),
            (0.55, place(y - 25, 2)),
            (1.22, place(y - 7, 7)),
            (1.85, place(y - 23, -5)),
            (2.01, place(y - 19, 1, 0.69, 0.97), UP),
        ]
        across.append((2.01, pose(right - CX), LAUNCH))
    return across, body, name


def land(score, kind, across, body, hat, pencil):
    """One arc, contact, compression, recoil, then a smaller settling motion."""
    hit = HOME[kind]
    rest = hit + 0.46
    launch = body[-1][0]
    peak = launch + (hit - launch) * (0.32 if kind == "peek" else 0.38)
    height = {"peek": 49, "write": 59, "bounce": 62, "drift": 61}[kind]
    if pencil:
        height = max(height, 60)
    if hat:
        height = max(78, height)
    soft = kind == "drift"
    across.extend([(hit, pose(4 if soft else 7)), (hit + 0.21, pose(-1.5)), (rest, pose())])
    body.extend(
        [
            (peak, lift(height, 8 if soft else 12, 0.77, 1.003), DOWN),
            (hit, lift(CY - 1, -3, 0.99, 1.045)),
            (hit + 0.073, lift(CY + (2 if soft else 5), -4, 1, 0.95 if soft else 0.88), RELEASE),
            (hit + 0.225, lift(CY - (2 if soft else 5), 2, 1, 1.034)),
            (hit + 0.353, lift(CY + 1, -0.5, 1, 0.987)),
            (rest, pose()),
        ]
    )
    score.cue("go", "go", rest, across)
    score.cue("hop", "arc", rest, body)
    score.cue(
        "shadow",
        "contact",
        rest,
        [
            (0, pose(sx=0.4, alpha=0)),
            (peak, pose(sx=0.4, alpha=0), DOWN),
            (hit, pose(sx=1, alpha=1)),
            (hit + 0.07, pose(sx=1.09, alpha=1)),
            (hit + 0.22, pose(sx=0.92, alpha=0.89)),
            (rest, pose(alpha=1)),
        ],
    )
    score.cue(
        "say",
        "say",
        0.52,
        [
            (0, pose(0, 3, -4, 0.68, alpha=0), RELEASE),
            (0.24, pose(0, -0.6, 1, 1.036, alpha=1)),
            (0.4, pose(sx=0.994, alpha=1)),
            (0.52, pose(alpha=1)),
        ],
        hit + 0.15,
    )
    return rest


def wardrobe(score, state, kind, rest):
    hit = HOME[kind]
    if "scarf" in state["items"]:
        score.cue(
            "tail",
            "wind",
            rest,
            [
                (0, pose()),
                (0.24, pose(turn=7)),
                (0.7, pose(turn=-33)),
                (1.18, pose(turn=-24)),
                (hit - 0.67, pose(turn=11)),
                (hit - 0.37, pose(turn=-50)),
                (hit - 0.06, pose(turn=-28)),
                (hit + 0.095, pose(turn=24)),
                (hit + 0.24, pose(turn=-10)),
                (hit + 0.365, pose(turn=4)),
                (rest, pose()),
            ],
        )
    if "pencil" in state["items"] and kind == "write":
        # The mounting point is the tip. The eraser slips back behind the bread.
        draw = pose(-154, 43, 78, 0.92)
        score.cue(
            "pencil",
            "write",
            rest,
            [
                (0, draw),
                (1.63, draw),
                (1.79, pose(-142, 27, 72, 0.93)),
                (2.03, pose(-78, 33, 39, 0.79)),
                (2.24, pose(-4, 4, -4)),
                (2.38, pose(turn=2)),
                (hit + 0.09, pose(turn=-3)),
                (hit + 0.25, pose(turn=0.9)),
                (rest, pose()),
            ],
        )
    elif "pencil" in state["items"]:
        score.cue(
            "pencil",
            "tip",
            rest,
            [
                (0, pose()),
                (hit - 0.6, pose(turn=-1)),
                (hit - 0.29, pose(turn=4)),
                (hit + 0.068, pose(turn=-4)),
                (hit + 0.22, pose(turn=1.6)),
                (rest, pose()),
            ],
        )
    if set(state["items"]) & {"party", "beanie", "witch"}:
        score.cue(
            "hat",
            "flutter",
            rest,
            [
                (0, pose()),
                (0.95, pose(turn=-7)),
                (hit - 0.67, pose(turn=5)),
                (hit - 0.26, pose(turn=-9)),
                (hit + 0.06, pose(turn=9)),
                (hit + 0.23, pose(turn=-4)),
                (rest, pose()),
            ],
        )
    score.cue(
        "jam",
        "jiggle",
        rest,
        [
            (0, pose()),
            (hit - 0.4, pose(sx=1, sy=0.88)),
            (hit, pose(sx=1, sy=0.95)),
            (hit + 0.09, pose(sx=0.97, sy=1.27)),
            (hit + 0.23, pose(sx=1.05, sy=0.89)),
            (hit + 0.37, pose(sx=1, sy=1.055)),
            (rest, pose()),
        ],
    )


def blink(score, start, times, duration, length=1):
    frames = [(0, pose())]
    for t in times:
        frames.extend(
            [
                (t, pose(), DOWN),
                (t + 0.072 * length, pose(sx=1, sy=0.075)),
                (t + 0.104 * length, pose(sx=1, sy=0.075), RELEASE),
                (t + 0.245 * length, pose()),
            ]
        )
    frames.append((duration, pose()))
    score.cue("blink", "blink", duration, frames, start, True)


def curious(score, state, rest):
    # The eyes turn first, the little question mark reacts last.
    duration = 7.85
    hit = HOME["peek"]
    score.cue(
        "q",
        "notice",
        rest,
        [
            (0, pose(sx=0.52, alpha=0)),
            (hit + 0.075, pose(0, 11, -26, 0.56, alpha=0), RELEASE),
            (hit + 0.29, pose(0, -4, 10, 1.13, alpha=1)),
            (rest, pose(alpha=1)),
        ],
    )

    def repeat(part, name, frames):
        score.cue(part, name, duration, frames, rest, True)

    repeat(
        "hop",
        "tilt",
        [
            (0, pose()),
            (0.21, pose()),
            (0.7, pose(-5, -3, -11, 1.01)),
            (1.11, pose(-4, -1, -8)),
            (1.65, pose(-4, 0, -8)),
            (1.95, pose(-6, -3, -12, 1.02)),
            (2.55, pose(-4, -1, -9)),
            (2.96, pose(-4, 0, -8)),
            (3.13, pose(-2, 3, -5, 1.045, 0.93), UP),
            (3.42, pose(2, -14, 8, 0.985, 1.02), DOWN),
            (3.68, pose(5, 0, 10, 1, 1.02)),
            (3.75, pose(6, 3, 11, 1.066, 0.932), RELEASE),
            (3.99, pose(3, -2, 6, 0.99, 1.02)),
            (4.28, pose(3, 0, 7)),
            (5.03, pose(4, 0, 8)),
            (5.38, pose(6, -3, 12)),
            (5.89, pose(4, 0, 9)),
            (6.30, pose(4, 0, 9)),
            (6.9, pose(-1, -1, -2)),
            (7.4, pose()),
            (duration, pose()),
        ],
    )
    repeat(
        "look",
        "peek",
        [
            (0, pose()),
            (0.17, pose(-6, -3)),
            (1.37, pose(-6, -3)),
            (1.58, pose(-8, -1)),
            (2.49, pose(-7, -1)),
            (2.70, pose(-2, 0)),
            (2.92, pose(6, -5)),
            (4.6, pose(6, -5)),
            (4.88, pose(1, 1)),
            (5.13, pose(5, -5)),
            (6.09, pose(6, -5)),
            (6.42, pose()),
            (duration, pose()),
        ],
    )
    repeat(
        "q",
        "q",
        [
            (0, pose(alpha=1)),
            (0.25, pose(0, -2, 6, alpha=1)),
            (0.77, pose(-18, 6, -15, 1.02, alpha=1)),
            (1.25, pose(-14, 7, -7, alpha=1)),
            (1.72, pose(-14, 5, -6, alpha=1)),
            (2.09, pose(-18, 0, -16, 1.08, alpha=1)),
            (2.76, pose(-16, 5, -10, alpha=1)),
            (3.17, pose(-12, 9, -12, 0.92, alpha=1), UP),
            (3.52, pose(9, -14, 21, 1.06, alpha=1), DOWN),
            (3.83, pose(14, 4, 10, alpha=1)),
            (4.25, pose(12, 0, 14, alpha=1)),
            (5, pose(10, 3, 12, alpha=1)),
            (5.55, pose(15, -4, 19, 1.08, alpha=1)),
            (6.41, pose(11, 2, 9, alpha=1)),
            (7.1, pose(-2, -2, -4, alpha=1)),
            (duration, pose(alpha=1)),
        ],
    )
    repeat(
        "shadow",
        "shadow",
        [
            (0, pose(alpha=1)),
            (3.13, pose(alpha=1), UP),
            (3.42, pose(sx=0.78, alpha=0.63), DOWN),
            (3.74, pose(sx=1.08, alpha=1)),
            (3.99, pose(sx=0.97, alpha=0.93)),
            (4.22, pose(alpha=1)),
            (duration, pose(alpha=1)),
        ],
    )
    if "scarf" in state["items"]:
        repeat(
            "tail",
            "flap",
            [
                (t, pose(turn=r))
                for t, r in (
                    (0, 0),
                    (0.66, 14),
                    (1, -4),
                    (1.36, 6),
                    (2.12, 11),
                    (2.85, 7),
                    (3.29, -21),
                    (3.66, -8),
                    (3.82, 27),
                    (4.03, -16),
                    (4.31, -4),
                    (4.65, -7),
                    (5.64, -13),
                    (6.42, -5),
                    (7, 7),
                    (7.4, -2),
                    (duration, 0),
                )
            ],
        )
    repeat(
        "jam",
        "stretch",
        [
            (0, pose()),
            (2.79, pose()),
            (3.41, pose(sx=1, sy=0.85)),
            (3.8, pose(sx=0.955, sy=1.27)),
            (4, pose(sx=1, sy=0.91)),
            (4.27, pose()),
            (duration, pose()),
        ],
    )
    blink(score, rest, [1.1, 2.75, 5.76, 6.18], duration)


def compose(state, theme, skin, text, size, base):
    """Return the CSS and the original letter and lens artwork."""
    score = Score()
    kind = mochi.entrance(state)
    mood = state["mood"]
    css, name, glass = mochi.enter(kind, theme, skin, text, size, base)
    if kind == "sleep":
        sleep(score)
    else:
        xs = list(centers(text, size))
        y = base - size * 0.36
        hat = bool(set(state["items"]) & {"party", "beanie", "witch"})
        # Give the tallest paper hats clearance above the name.
        place = partial(lift, clearance=69 if hat else 0)
        if kind == "peek":
            across, body = examine(score, xs, y, place)
            css = ""
        else:
            css = css.split(".go{", 1)[0]
            across, body, name = cross_name(score, kind, xs, y, name, place)
        rest = land(score, kind, across, body, hat, "pencil" in state["items"])
        wardrobe(score, state, kind, rest)
        hit = HOME[kind]
        score.cue(
            "breathe",
            "breathe",
            4.68,
            [
                (0, pose()),
                (1.4, pose(0, -2.3, 0.4, 0.991, 1.015)),
                (3.51, pose(0, 1.95, -0.3, 1.009, 0.986)),
                (4.68, pose()),
            ],
            rest,
            True,
            GLIDE,
        )
        score.cue(
            "look",
            "follow",
            rest,
            [
                (0, pose(-6, 3)),
                (0.38, pose(-7, 4)),
                (hit - 0.97, pose(-6, 3)),
                (hit - 0.84, pose(-7, 1)),
                (hit - 0.62, pose(6, -2)),
                (hit - 0.22, pose(6, 0)),
                (hit + 0.08, pose(1, 3)),
                (rest, pose()),
            ],
        )
        score.cue(
            "blink",
            "squint",
            rest,
            [
                (0, pose()),
                (hit - 0.74, pose()),
                (hit - 0.66, pose(sx=1, sy=0.15)),
                (hit - 0.53, pose()),
                (hit - 0.07, pose()),
                (hit + 0.031, pose(sx=1, sy=0.075), RELEASE),
                (hit + 0.202, pose()),
                (rest, pose()),
            ],
        )
        {"curious": curious, "focused": focused, "thrilled": thrilled, "daydreaming": dream}[mood](
            score, state, rest
        )
    return BASE + css + score.css() + QUIET, name, glass


def focused(score, state, rest):
    # Read across a line, pause, drop to the next one. Then a firm little nod.
    period = 5.34
    score.cue(
        "look",
        "scan",
        period,
        [
            (0, pose()),
            (0.2, pose(-5, -2)),
            (0.56, pose(-5, -2)),
            (0.75, pose(-1, -2)),
            (1.03, pose(-1, -2)),
            (1.25, pose(4, -2)),
            (1.63, pose(4, -2)),
            (1.85, pose(-5, 3)),
            (2.13, pose(-5, 3)),
            (2.37, pose(0, 3)),
            (2.76, pose(0, 3)),
            (2.96, pose(4, 3)),
            (3.52, pose(4, 3)),
            (3.85, pose(0, -1)),
            (4.1, pose(0, 3)),
            (4.46, pose()),
            (period, pose()),
        ],
        rest,
        True,
    )
    score.cue(
        "hop",
        "nod",
        period,
        [
            (0, pose()),
            (0.48, pose(-2, 1, -4)),
            (1.56, pose(1, 0, 2)),
            (1.94, pose(-3, 3, -4, 1.016, 0.985)),
            (3.31, pose(1, 2, 2)),
            (3.86, pose(2, -3, 4, 0.99, 1.025)),
            (4.07, pose(0, 4, -5, 1.055, 0.93), RELEASE),
            (4.32, pose(-1, -2, 1, 0.985, 1.028)),
            (4.6, pose(0, 0.6, -1)),
            (period, pose()),
        ],
        rest,
        True,
    )
    if "pencil" in state["items"]:
        score.cue(
            "pencil",
            "tap",
            period,
            [
                (0, pose()),
                (1.7, pose(turn=1)),
                (1.94, pose(turn=-3)),
                (2.19, pose(turn=1)),
                (3.6, pose()),
                (3.99, pose(turn=2)),
                (4.14, pose(turn=-6)),
                (4.35, pose(turn=3)),
                (4.55, pose(turn=-1)),
                (period, pose()),
            ],
            rest,
            True,
        )
    if "scarf" in state["items"]:
        score.cue(
            "tail",
            "flap",
            period,
            [
                (0, pose()),
                (0.72, pose(turn=4)),
                (1.67, pose(turn=-3)),
                (2, pose(turn=9)),
                (3.74, pose(turn=-3)),
                (4.17, pose(turn=17)),
                (4.42, pose(turn=-6)),
                (period, pose()),
            ],
            rest,
            True,
        )
    blink(score, rest, [1.66, 3.97], period)


def thrilled(score, state, rest):
    # A high leap and a half-sized answer, followed by time to rest.
    period = 4.32

    def repeat(part, name, frames):
        score.cue(part, name, period, frames, rest, True)

    repeat(
        "hop",
        "hop",
        [
            (0, pose()),
            (0.19, pose()),
            (0.42, pose(-2, 5, -4, 1.11, 0.87), UP),
            (0.76, pose(-5, -34, -11, 0.975, 1.045), DOWN),
            (1.09, pose(-3, -1, -3, 0.977, 1.045)),
            (1.17, pose(-2, 5, 2, 1.105, 0.87), UP),
            (1.46, pose(6, -20, 11, 0.98, 1.035), DOWN),
            (1.73, pose(5, -1, 5, 0.99, 1.03)),
            (1.806, pose(4, 4, 2, 1.086, 0.90), UP),
            (1.98, pose(1, -4, -3, 0.98, 1.025), DOWN),
            (2.15, pose(0, 1, 1, 1.022, 0.979)),
            (2.46, pose()),
            (3.18, pose(0, -1, 2)),
            (3.82, pose(0, 0, -1)),
            (period, pose()),
        ],
    )
    repeat(
        "shadow",
        "shadow",
        [
            (0, pose(alpha=1)),
            (0.42, pose(sx=1.07, alpha=1), UP),
            (0.76, pose(sx=0.63, alpha=0.42), DOWN),
            (1.17, pose(sx=1.095, alpha=1), UP),
            (1.46, pose(sx=0.79, alpha=0.57), DOWN),
            (1.806, pose(sx=1.08, alpha=1)),
            (1.98, pose(sx=0.93, alpha=0.86)),
            (2.28, pose(alpha=1)),
            (period, pose(alpha=1)),
        ],
    )
    repeat(
        "jam",
        "wobble",
        [
            (t, pose(sx=1, sy=amount))
            for t, amount in (
                (0, 1),
                (0.47, 0.92),
                (0.8, 1.19),
                (1.04, 0.78),
                (1.21, 1.39),
                (1.4, 0.94),
                (1.7, 0.86),
                (1.88, 1.27),
                (2.02, 0.94),
                (2.22, 1.08),
                (2.52, 1),
                (period, 1),
            )
        ],
    )
    for cls, factor in [("pencil", 0.28), ("tail", 1), ("hat", 0.45)]:
        if cls != "tail" or "scarf" in state["items"]:
            repeat(
                cls,
                cls + "Kick",
                [
                    (t, pose(turn=a * factor))
                    for t, a in (
                        (0, 0),
                        (0.41, 7),
                        (0.84, 12),
                        (1.08, -22),
                        (1.24, 17),
                        (1.53, -14),
                        (1.77, -24),
                        (1.92, 19),
                        (2.12, -7),
                        (2.29, 5),
                        (2.57, 0),
                        (period, 0),
                    )
                ],
            )
    hidden = pose(sx=0.62, alpha=0)
    for part, name, contact, rotation in (("p0", "pop", 1.08, 64), ("p1", "pop2", 1.72, -52)):
        far = f"translate(var(--x),var(--y)) rotate({rotation}deg) scale(.84);opacity:0"
        mid = f"translate(calc(var(--x) * .68),calc(var(--y) * .68)) rotate({rotation * 0.6}deg) scale(1);opacity:1"
        repeat(
            part,
            name,
            [
                (0, hidden),
                (contact, hidden, RELEASE),
                (contact + 0.36, mid, UP),
                (contact + 0.9, far),
                (period, far),
            ],
        )
    blink(score, rest, [0.31, 1.04, 3.07], period, 0.79)


def dream(score, state, rest):
    # The eye follows something overhead. The hat catches up after each turn.
    period = 7.16

    def repeat(part, name, frames):
        score.cue(part, name, period, frames, rest, True, GLIDE)

    repeat(
        "hop",
        "drift",
        [
            (0, pose()),
            (1.24, pose(6, -8, 6)),
            (2.14, pose(5, -6, 5)),
            (3.29, pose(-7, -4, -8)),
            (4.83, pose(-6, 4, -4, 1.02, 0.975)),
            (5.31, pose(-5, 5, -4, 1.02, 0.962)),
            (6.08, pose(3, -4, 4, 0.99, 1.018)),
            (period, pose()),
        ],
    )
    repeat(
        "look",
        "wander",
        [
            (0, pose()),
            (0.46, pose(5, -6)),
            (1.75, pose(5, -6)),
            (2.49, pose(-6, -4)),
            (3.65, pose(-6, -4)),
            (4.43, pose(-2, 3)),
            (5.5, pose(-2, 3)),
            (5.81, pose(2, -2)),
            (6.58, pose()),
            (period, pose()),
        ],
    )
    repeat(
        "hat",
        "bob",
        [
            (0, pose()),
            (1.4, pose(turn=-6)),
            (2.57, pose(turn=2)),
            (3.54, pose(turn=8)),
            (4.96, pose(turn=-2)),
            (5.48, pose(turn=3)),
            (6.01, pose(turn=-8)),
            (6.44, pose(turn=4)),
            (period, pose()),
        ],
    )
    repeat(
        "shadow",
        "float",
        [
            (0, pose(alpha=1)),
            (1.24, pose(sx=0.83, alpha=0.67)),
            (3.3, pose(sx=0.91, alpha=0.77)),
            (5.05, pose(sx=1.06, alpha=1)),
            (6.15, pose(sx=0.94, alpha=0.8)),
            (period, pose(alpha=1)),
        ],
    )
    if "scarf" in state["items"]:
        repeat(
            "tail",
            "sway",
            [
                (0, pose()),
                (1.52, pose(turn=-13)),
                (3.89, pose(turn=15)),
                (5.3, pose(turn=4)),
                (6.32, pose(turn=-9)),
                (period, pose()),
            ],
        )
    repeat(
        "blink",
        "blink",
        [
            (0, pose()),
            (1.49, pose()),
            (1.59, pose(sx=1, sy=0.1)),
            (1.78, pose()),
            (3.82, pose()),
            (4.64, pose(sx=1, sy=0.38)),
            (4.94, pose(sx=1, sy=0.075)),
            (5.4, pose(sx=1, sy=0.075), RELEASE),
            (5.7, pose(sx=1, sy=1.04)),
            (6.01, pose()),
            (period, pose()),
        ],
    )


def sleep(score):
    # A long exhale with a tiny second catch. The cap lags the breath.
    period = 7.9
    score.cue(
        "breathe",
        "doze",
        period,
        [
            (0, pose()),
            (1.86, pose(0, -4, -3, 0.977, 1.042)),
            (2.14, pose(0, -3.5, -3, 0.98, 1.037)),
            (4.81, pose(0, 3, 2, 1.038, 0.948)),
            (5.52, pose(0, 3.1, 2, 1.04, 0.944)),
            (5.87, pose(0, 1.3, 0.8, 1.015, 0.98)),
            (6.26, pose(0, 2.9, 1.5, 1.033, 0.957)),
            (period, pose()),
        ],
        0,
        True,
        GLIDE,
    )
    score.cue(
        "hat",
        "snooze",
        period,
        [
            (0, pose()),
            (2.23, pose(0, -1, -3)),
            (5.35, pose(0, 1.5, 4)),
            (6.02, pose(0, -0.5, -2)),
            (6.51, pose(0, 1, 2)),
            (period, pose()),
        ],
        0,
        True,
        GLIDE,
    )
    score.cue(
        "tail",
        "hush",
        period,
        [
            (0, pose()),
            (2.41, pose(turn=7)),
            (5.46, pose(turn=-4)),
            (6.03, pose(turn=5)),
            (6.59, pose(turn=-2)),
            (period, pose()),
        ],
        0,
        True,
        GLIDE,
    )
    score.cue(
        "z",
        "z",
        5.4,
        [
            (0, pose(0, 6, -10, 0.52, alpha=0)),
            (0.93, pose(12, -7, 4, 0.78, alpha=0.72)),
            (2.54, pose(13, -28, -9, 1, alpha=0.8)),
            (4.49, pose(37, -51, 8, 1.14, alpha=0.32)),
            (5.4, pose(44, -57, 6, 1.19, alpha=0)),
        ],
        0,
        True,
        "linear",
    )
    score.rules.append(".z1{animation-delay:-1.8s}.z2{animation-delay:-3.6s}")
