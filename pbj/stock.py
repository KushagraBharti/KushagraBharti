"""Freeze the unmoving washes once, while leaving the grain and drawings scalable."""

from base64 import b64encode
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "paper"


def name(mood, theme):
    return ROOT / f"{mood}-{theme}.png"


def backdrop(svg):
    """Only Mochi's paper layers, before the first letter or any of the companion."""
    start = svg.index('<g clip-path="url(#card)">')
    stop = svg.index("</g><text", start) + len("</g>")
    return svg[start:stop]


def apply(svg, mood, theme):
    """A tiny repeat of the same noise avoids repainting 830 × 260 pixels of grain."""
    encoded = b64encode(name(mood, theme).read_bytes()).decode("ascii")
    pigment = f'<image width="830" height="260" href="data:image/png;base64,{encoded}"/>'
    tile = (
        '<defs><pattern id="tooth" width="128" height="128" patternUnits="userSpaceOnUse">'
        '<rect width="128" height="128" filter="url(#grain)"/></pattern></defs>'
        '<rect width="830" height="260" rx="14" fill="url(#tooth)"/>'
    )
    svg = svg.replace(backdrop(svg), pigment, 1)
    svg = svg.replace('<rect width="830" height="260" rx="14" filter="url(#grain)"/>', tile, 1)
    grain = '<filter id="grain" filterUnits="userSpaceOnUse" x="0" y="0"'
    return svg.replace(grain + ' width="830" height="260"', grain + ' width="128" height="128"')


def refresh():
    """Optional maintainer command. The normal generator uses the ten saved layers."""
    import shutil

    import mochi
    from playwright.sync_api import sync_playwright

    ROOT.mkdir(exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=shutil.which("chromium"))
        page = browser.new_page(viewport={"width": mochi.W, "height": mochi.H})
        for mood in mochi.MOODS:
            state = {"mood": mood, "items": [], "week": 0, "year": 0, "when": "today", "count": 0}
            for theme in mochi.THEMES:
                source = mochi.draw(state, theme, {"name": ".", "role": "", "fields": ""})
                defs = source.split("<defs>", 1)[1].split("</defs>", 1)[0]
                page.set_content(
                    "<style>body{margin:0}</style>"
                    '<svg xmlns="http://www.w3.org/2000/svg" width="830" height="260" viewBox="0 0 830 260">'
                    f"<defs>{defs}</defs>{backdrop(source)}</svg>"
                )
                page.screenshot(omit_background=True, path=name(mood, theme))
        browser.close()


if __name__ == "__main__":
    refresh()
