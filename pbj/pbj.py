"""PB&J, a hand-drawn wedge inspired by the sandwich in Kushagra's film.

The character lives inside Mochi's original entrance, hop and breathing groups.
All points below use the same 830 by 260 viewBox as the profile card.
"""

import mochi

# Move each original accessory to sit on the peak of a triangular slice.
# Each tuple gives the x/y adjustment, scale and angle about the head.
COSTUME = {
    "beanie": (-8, -12, 0.61, 6),
    "nightcap": (-10, -6, 0.83, -7),
    "party": (-13, -6, 0.83, 3),
    "witch": (-11, -9, 0.7, 0),
    "pencil": (4, 2.5, 0.959, -12.7),
}

# Each layer has its own edge. The two fillings press out between the slices.
BACK = "M-23-38Q-14-59 1-56Q6-56 15-46Q34-23 59 5Q74 22 57 32Q44 40 29 42L-22 3Z"
EDGE = "M-22-41Q-6-61 4-51Q22-32 34-16Q50 2 59 16Q63 28 52 33L28 42Z"
PEANUT = (
    "M-20-43Q-13-55-4-51Q5-48 9-42Q13-38 15-32Q27-21 30-15Q41-9 43 0Q53 11 54 23Q53 32 43 38L28 40Z"
)
JELLY = (
    "M-24-41C-20-46-17-51-9-48Q-2-46 3-38Q5-35 12-29"
    "C19-26 18-20 25-16Q33-11 36-3Q46 5 48 13Q56 27 44 36Q39 39 29 40Z"
)
CRUST = (
    "M-60 19C-52 1-42-20-29-39Q-21-52-10-41C10-21 27 0 43 22Q54 39 34 41Q-5 46-47 41Q-68 40-60 19Z"
)
FRONT = "M-54 22Q-40-12-24-36Q-20-43-14-37C4-19 20 0 38 24Q45 35 33 36Q-5 41-45 36Q-60 35-54 22Z"
DROP = "M14-25Q12-21 16-18Q21-14 20-10C19-2 27-2 27-8Q27-13 33-8L28-14Z"


def gradient(name, colors, center=None):
    kind = "radialGradient" if center else "linearGradient"
    if center:
        x, y, r = center
        pos = f'cx="{x}" cy="{y}" r="{r}"'
    else:
        pos = 'x1=".5" y1="0" x2=".5" y2="1"'
    stops = "".join(
        f'<stop offset="{i / (len(colors) - 1):.3f}" stop-color="#{color}"/>'
        for i, color in enumerate(colors)
    )
    return f'<{kind} id="{name}" {pos}>{stops}</{kind}>'


def bread():
    """Soft upper light, two golden crusts and a strawberry seam."""
    paint = "".join(
        [
            gradient("back", ("ffd18b", "ce6d39", "9b4e2d")),
            gradient("side", ("fff3ce", "ffd999", "f7bc75", "b96f44"), (0.51, 0.14, 0.94)),
            gradient("peanut", ("fbb652", "df842c", "c55a1a", "a14223")),
            gradient("preserve", ("ff7983", "c92851", "8a183e", "5c1d38"), (0.62, 0.09, 0.87)),
            gradient("crust", ("ffd388", "df833e", "b36133", "77362d"), (0.46, 0.08, 0.98)),
            gradient("surface", ("fff9e6", "ffebc2", "f5d093", "da8b5b"), (0.54, 0.24, 0.92)),
            gradient("drip", ("e64a68", "c92550", "9c1843"), (0.63, 0.1, 0.89)),
            gradient("blush", ("fe8f6e", "f9bb81", "faded0"), (0.5, 0.5, 0.53)),
        ]
    )
    return f"""<g id="sandwich" filter="url(#paint)">
      <defs>{paint}</defs>
      <g transform="translate({mochi.CX - 2} {mochi.CY + 1}) scale(.93 .98)">
        <path fill="url(#back)" d="{BACK}"/>
        <path fill="url(#side)" d="{EDGE}"/>
        <path fill="url(#peanut)" d="{PEANUT}"/>
        <path fill="url(#preserve)" d="{JELLY}"/>
        <path fill="url(#crust)" d="{CRUST}"/>
        <path fill="url(#surface)" d="{FRONT}"/>
        <path fill="#fff3cc" opacity=".65" d="M-54 21Q-39-17-24-36Q-20-41-16-39Q-22-38-31-20Q-46 7-54 21Z"/>
        <path class="jam" fill="url(#drip)" d="{DROP}"/>
        <path fill="#ffb8a5" opacity=".61" d="M-9-46Q1-41 2-37L11-29Q8-30 4-32Q-1-40-9-46Z"/>
        <g fill="#ae5d35" fill-opacity=".34">
          <ellipse cx="-24" cy="-13" rx="2.1" ry="1.62"/><circle cx="-18" cy="-16" r="1.18"/>
          <circle cx="-21" cy="-21" r=".77"/><circle cx="6" cy="-7" r="1.22"/>
          <circle cx="-4" cy="26" r="1.44"/><circle cx="-9" cy="24" r=".9"/><circle cx="-41" cy="24" r=".95"/>
        </g>
        <g opacity=".31" fill="url(#blush)">
          <ellipse cx="-35" cy="21" rx="8" ry="5"/><ellipse cx="8" cy="20" rx="8" ry="5"/>
        </g>
      </g>
    </g>"""


def position(art, dx, dy, scale, angle=0):
    """Reposition the source drawing without touching the animations within it."""
    x, y = mochi.CX, mochi.CY
    return f'<g transform="translate({x + dx} {y + dy}) rotate({angle}) scale({scale}) translate({-x} {-y})">{art}</g>'


def sandwich(state, eyes):
    """Fit Mochi's own gaze and wardrobe to the bread, with the pencil tucked behind."""
    items = state["items"]
    hat = next((item for item in items if item in COSTUME and item != "pencil"), None)
    pencil = position(mochi.pencil(), *COSTUME["pencil"]) if "pencil" in items and not hat else ""
    scarf = position(mochi.scarf(moving=True), -1, 8, "1.2 .85") if "scarf" in items else ""
    cap = position(mochi.hat(hat), *COSTUME[hat]) if hat else ""
    return "".join(
        [
            f'<g class="pencil"><g filter="url(#cut)">{pencil}</g></g>' if pencil else "",
            bread(),
            position(eyes, -14, 11, 0.694),
            f'<g filter="url(#cut)">{scarf}<g class="hat">{cap}</g></g>',
        ]
    )
