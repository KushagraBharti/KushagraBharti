"""Original PB&J mascot: a layered, hand-drawn vector sandwich."""
import random

BREAD = "M -80 75 Q -89 72 -90 59 L -87 -30 Q -110 -43 -98 -66 Q -88 -87 -56 -95 Q -20 -102 0 -81 Q 25 -103 60 -94 Q 94 -86 100 -63 Q 108 -43 88 -29 L 88 57 Q 88 75 72 77 Z"
INNER = "M -73 62 Q -78 59 -78 49 L -74 -35 Q -94 -46 -85 -61 Q -72 -79 -49 -82 Q -15 -86 0 -65 Q 20 -87 47 -82 Q 74 -78 85 -63 Q 96 -46 74 -34 L 76 47 Q 77 62 64 63 Z"
def defs():
    return f'''<linearGradient id="crust" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#eba951"/><stop offset=".43" stop-color="#c77e37"/><stop offset="1" stop-color="#965022"/></linearGradient>
    <linearGradient id="crumb" x1="0" y1="0" x2=".8" y2="1"><stop stop-color="#fff6d8"/><stop offset=".52" stop-color="#fce3ad"/><stop offset="1" stop-color="#e9bd7b"/></linearGradient>
    <linearGradient id="jelly" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#e8658c"/><stop offset=".45" stop-color="#a72d66"/><stop offset="1" stop-color="#5f214f"/></linearGradient>
    <linearGradient id="butter" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#e7b470"/><stop offset="1" stop-color="#a9622b"/></linearGradient>
    <mask id="bitemask" x="-150" y="-140" width="300" height="280" maskUnits="userSpaceOnUse"><rect x="-150" y="-140" width="300" height="280" fill="white"/><circle cx="100" cy="-93" r="28" fill="black"/><circle cx="122" cy="-73" r="20" fill="black"/><circle cx="83" cy="-111" r="22" fill="black"/></mask><clipPath id="crumbclip"><path d="{INNER}"/></clipPath>
    <filter id="toastshadow" x="-35%" y="-35%" width="180%" height="190%"><feDropShadow dx="0" dy="9" stdDeviation="9" flood-color="#1b0b22" flood-opacity=".25"/></filter>'''

def draw(mood="curious"):
    rng=random.Random(142)
    texture="".join(f'<ellipse cx="{rng.randrange(-80,79)}" cy="{rng.randrange(-82,63)}" rx="{rng.uniform(.45,2.0):.2f}" ry="{rng.uniform(.35,1.0):.2f}" fill="{rng.choice(["#b9753b","#efc679","#fff7e2"])}" opacity="{rng.uniform(.10,.32):.2f}"/>' for _ in range(170))
    if mood=="resting":
        eyes='<path d="M-39 -4 q 10 8 20 0 M20 -4 q 10 8 20 0" fill="none" stroke="#43281d" stroke-width="3.4" stroke-linecap="round"/>'
        mouth='<path d="M-5 19 q5 2 10 0" stroke="#754136" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
    elif mood=="celebrating":
        eyes='<path d="M-42 -2 q 10 -14 20 0 M18 -2 q10 -14 20 0" fill="none" stroke="#43281d" stroke-width="4.2" stroke-linecap="round"/>'
        mouth='<path d="M-12 13 Q0 23 12 13 Q6 31 0 31 Q-8 30 -12 13Z" fill="#652a3d"/><path d="M-6 27 Q0 21 6 27" stroke="#eb829b" stroke-width="2.2" stroke-linecap="round"/>'
    else:
        eyes=f'<g class="blink"><ellipse cx="-29" cy="-5" rx="6.4" ry="9" fill="#3a2623"/><ellipse cx="29" cy="-5" rx="6.4" ry="9" fill="#3a2623"/><circle cx="-26" cy="-8" r="2" fill="#fff9e7"/><circle cx="32" cy="-8" r="2" fill="#fff9e7"/></g>'
        mouth='<path d="M-9 15 Q0 23 9 15" stroke="#5d382e" stroke-width="2.9" fill="none" stroke-linecap="round"/>'
    arms = '<path d="M-81 35 Q-111 38 -114 17 M93 31 Q119 13 119 -2" stroke="#7e452a" stroke-width="5" fill="none" stroke-linecap="round"/><circle cx="-114" cy="17" r="6.4" fill="#c98c58"/><circle cx="119" cy="-2" r="6.4" fill="#c98c58"/>' if mood=="celebrating" else '<path d="M-82 29 Q-108 45 -112 32 M94 28 Q117 39 120 25" stroke="#7e452a" stroke-width="5" fill="none" stroke-linecap="round"/><circle cx="-112" cy="32" r="6.4" fill="#c98c58"/><circle cx="120" cy="25" r="6.4" fill="#c98c58"/>'
    return f'''<g>
    <g stroke="#70422c" stroke-width="5" fill="none" stroke-linecap="round"><path d="M-41 69 Q-47 90 -52 92 l-8 0"/><path d="M41 69 Q50 90 55 91 l8 0"/></g>
    {arms}
    <g mask="url(#bitemask)">
    <path d="{BREAD}" transform="translate(20 -12)" fill="url(#crust)" stroke="#9a5c2e" stroke-width="1.4"/>
    <path d="{INNER}" transform="translate(20 -12)" fill="#edbd77"/>
    <path d="{BREAD}" transform="translate(15 -8)" fill="url(#butter)" stroke="#985a2d" stroke-width="1.8"/>
    <path d="{BREAD}" transform="translate(9 -4)" fill="url(#jelly)" stroke="#76224f" stroke-width="2.2"/>
    <path d="M82 32 Q101 37 101 51 Q101 61 94 60 Q88 59 91 47Z" fill="#aa3665"/><path d="M94 44 Q98 46 96 52" stroke="#f08bac" stroke-width="1.3" fill="none" stroke-linecap="round"/>
    <path d="{BREAD}" fill="url(#crust)" stroke="#9f632f" stroke-width="1.2"/>
    <path d="{INNER}" fill="url(#crumb)"/>
    <g clip-path="url(#crumbclip)">{texture}<path d="M-78 -34 Q-96 -47 -83 -63 Q-66 -85 -46 -80" stroke="#fff7df" stroke-width="3.6" fill="none" opacity=".68" stroke-linecap="round"/></g>
    </g><path d="M-62 -68 L-42 -56 M-49 -75 L-28 -63 M-21 51 L-5 61 M-7 43 L10 55" stroke="#b27849" stroke-width="2.4" opacity=".22" stroke-linecap="round"/>
    <ellipse cx="-48" cy="9" rx="10" ry="5" fill="#de877c" opacity=".62"/><ellipse cx="48" cy="9" rx="10" ry="5" fill="#de877c" opacity=".62"/>
    {eyes}{mouth}<circle cx="113" cy="-83" r="2.8" fill="#edc88c"/><circle cx="122" cy="-92" r="1.8" fill="#d99857"/><circle cx="110" cy="-111" r="1.8" fill="#edc88c"/>
    </g>'''
