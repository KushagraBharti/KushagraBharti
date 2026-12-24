"""Kushagra's installed Mochi profile card, with a triangular sandwich as the companion."""

import argparse
import datetime as dt
import json
import re
import sys
from html import escape
from pathlib import Path

import mochi
import motion
import stock

from pbj import sandwich

HERE = Path(__file__).resolve().parent
PROFILE = {
    "name": "Kushagra Bharti",
    "role": "Building and researching AI",
    "fields": "AI agents, RL environments, quantitative systems",
}


def calendar(path, user):
    """Read a real graph or an offline calendar. Reject a broken feed before writing files."""
    if path is None:
        if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", user):
            raise ValueError("invalid GitHub login")
        days, kinds, _ = mochi.load(None, user)
        today = dt.datetime.now(dt.timezone.utc).date()
        if not days or abs((max(days) - today).days) > 1:
            raise ValueError("stale public contribution calendar")
    else:
        data = json.loads(path.read_text(encoding="utf-8"))
        days = {dt.date.fromisoformat(k): v for k, v in data.get("days", data).items()}
        kinds = data.get("kinds", {})
    if len(days) < 300 or (max(days) - min(days)).days + 1 != len(days):
        raise ValueError("incomplete contribution calendar")
    if any(type(v) is not int or v < 0 for v in days.values()):
        raise ValueError("invalid daily contribution count")
    if not isinstance(kinds, dict) or any(type(v) is not int or v < 0 for v in kinds.values()):
        raise ValueError("invalid contribution type counts")
    return days, kinds


def render(state, theme, me):
    """Keep the paper, lettering, stats and speech. Give the sandwich its own acting."""
    svg = mochi.draw(state, theme, me, portrait=sandwich, motion=motion.compose)
    svg = stock.apply(svg, state["mood"], theme)
    svg = svg.replace("A small round creature beside the words", "PB&amp;J, a little sandwich,", 1)
    notices = "\n".join(
        (HERE / file).read_text(encoding="utf-8") for file in ("LICENSE", "OFL.txt")
    )
    return svg.replace("<style>", f"<metadata>{escape(notices)}</metadata><style>", 1)


def still(svg):
    """Bake Mochi's reduced-motion pose into an animation-free copy for README picture sources."""
    before, css = svg.split("<style>", 1)
    style, after = css.split("</style>", 1)
    # The original text rule and embedded font are the same in all moods.
    kind = style.split(".hop{", 1)[0]
    pause = (
        ".glass,.pop{opacity:0}.name tspan{stroke-opacity:0}"
        ".z{opacity:.7}.z1{transform:translate(12px,-22px)}.z2{transform:translate(24px,-44px)}"
    )
    after = re.sub(r' style="animation-delay:[0-9.]+s"', "", after)
    return before + "<style>" + kind + pause + "</style>" + after


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("days", nargs="?", type=Path, help="saved contribution calendar")
    parser.add_argument("--fixture", type=Path, help="saved calendar and optional activity types")
    parser.add_argument("--user", default="KushagraBharti")
    for field, default in PROFILE.items():
        parser.add_argument("--" + field, default=default)
    parser.add_argument(
        "--south", action="store_true", help="switch the winter months to June–August"
    )
    parser.add_argument("--mood", choices=list(mochi.MOODS), help="preview a particular mood")
    parser.add_argument("--items", help="override the accessories for a preview")
    parser.add_argument("--out", type=Path, default=Path("."))
    args = parser.parse_args()
    if args.days and args.fixture:
        parser.error("provide only one calendar")
    try:
        days, kinds = calendar(args.fixture or args.days, args.user)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        sys.exit(f"Couldn't read the contribution calendar ({exc}). Existing files preserved.")
    me = {k: getattr(args, k).strip() for k in PROFILE}
    me["name"] = me["name"] or args.user
    state = mochi.read(
        mochi.pretend(days, args.mood) if args.mood else days, kinds, args.south, args.mood
    )
    if args.items is not None:
        items = [i.strip() for i in args.items.split(",") if i.strip()]
        if set(items) - {"pencil", "scarf", "glasses", "party", "nightcap", "beanie", "witch"}:
            parser.error("unknown accessory")
        state["items"] = items
    cards = {}
    for theme in mochi.THEMES:
        svg = render(state, theme, me)
        cards[f"pbj-{theme}.svg"] = svg
        cards[f"pbj-{theme}-still.svg"] = still(svg)
    args.out.mkdir(exist_ok=True, parents=True)
    for file, svg in cards.items():
        (args.out / file).write_text(svg, encoding="utf-8")
    details = ", ".join([state["mood"], *state["items"]])
    print(f"PB&J is {details} ({state['week']:,} this week, {state['year']:,} this year)")


if __name__ == "__main__":
    main()
