"""Optional browser proof. Requires Playwright and a Chromium browser."""

import argparse
import shutil
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright
from test_profile import MOODS, ROOT, fixture, generate


def check(browser, reduced_browser, mood, directory, save):
    # Intercept a local origin in memory. Only the exact README fragment and
    # generated images can load. No requests leave the machine.
    intro = (ROOT / "README.md").read_text().split("</p>", 1)[0] + "</p>"
    markup = (
        "<style>html{color-scheme:light dark}body,p{margin:0}body{background:#fff}"
        "@media(prefers-color-scheme:dark){body{background:#0d1117}}"
        "img{display:block;max-width:100%;margin:auto}</style>" + intro
    )

    def route_request(route):
        name = route.request.url.removeprefix("https://preview.test/")
        if not name:
            route.fulfill(content_type="text/html", body=markup)
        elif name in (
            "pbj-dark.svg",
            "pbj-light.svg",
            "pbj-dark-still.svg",
            "pbj-light-still.svg",
        ):
            route.fulfill(content_type="image/svg+xml", path=directory / name)
        else:
            route.abort()

    page = browser.new_page(viewport={"width": 830, "height": 300}, reduced_motion="reduce")
    page.route("**/*", route_request)
    img = page.locator("img")
    for theme in ("dark", "light"):
        page.emulate_media(color_scheme=theme, reduced_motion="reduce")
        page.goto("https://preview.test/")
        img.evaluate("img=>img.decode()")
        assert img.evaluate("img=>img.currentSrc").endswith(f"pbj-{theme}-still.svg")
        for width in (360, 830):
            page.set_viewport_size({"width": width, "height": 300})
            box = img.bounding_box()
            assert box["width"] == width and abs(box["height"] - width * 260 / 830) < 1
            still = img.screenshot()
            page.wait_for_timeout(310)
            assert still == img.screenshot(), f"{theme} {mood} reduced motion failed"
            if save:
                (save / f"{mood}-{theme}-{width}.png").write_bytes(still)
        if save:
            page.set_viewport_size({"width": 2490, "height": 780})
            img.evaluate("img=>img.width=2490")
            img.screenshot(path=save / f"{mood}-{theme}.png")
            page.set_viewport_size({"width": 830, "height": 300})
        # Emulating media on the parent page alone does not propagate to
        # an SVG image in Chromium. Check its CSS in a second process
        # that has reduced motion enabled at the browser level.
        stand_alone = reduced_browser.new_page(
            viewport={"width": 830, "height": 260}, color_scheme=theme, reduced_motion="reduce"
        )
        stand_alone.route("**/*", route_request)
        stand_alone.goto("https://preview.test/")
        stand_alone.evaluate(
            """file=>{
            const img=document.createElement("img")
            img.src=file
            document.body.replaceChildren(img)
            return img.decode()
        }""",
            f"pbj-{theme}.svg",
        )
        embedded = stand_alone.locator("img")
        quiet = embedded.screenshot()
        stand_alone.wait_for_timeout(350)
        assert quiet == embedded.screenshot(), f"{theme} {mood} internal reduced motion failed"
        assert quiet == still, f"{theme} {mood} animated fallback differs from the still image"
        stand_alone.goto(f"https://preview.test/pbj-{theme}.svg")
        stand_alone.evaluate("document.fonts.ready")
        assert stand_alone.evaluate("document.getAnimations().length") == 0
        assert stand_alone.locator("svg").count() == 1
        stand_alone.close()
        page.emulate_media(reduced_motion="no-preference")
        page.reload()
        img.evaluate("img=>img.decode()")
        assert img.evaluate("img=>img.currentSrc").endswith(f"pbj-{theme}.svg")
        for width in (830, 360):
            page.set_viewport_size({"width": width, "height": 300})
            moving = img.screenshot()
            page.wait_for_timeout(650)
            assert moving != img.screenshot(), f"{theme} {mood} motion missing"
        print(f"{theme} {mood} OK at 360 and 830, still and animated", flush=True)
    page.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    if args.save:
        args.save.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        browser = p.chromium.launch(executable_path=shutil.which("chromium"))
        print("Chromium", browser.version, flush=True)
        reduced_browser = p.chromium.launch(
            executable_path=shutil.which("chromium"), args=["--force-prefers-reduced-motion"]
        )
        for mood in MOODS:
            out = Path(tmp)
            result = generate(fixture(mood), out)
            assert result.returncode == 0, result.stderr
            check(browser, reduced_browser, mood, out, args.save)
        reduced_browser.close()
        browser.close()


if __name__ == "__main__":
    main()
