"""Exercise the same generator command used by the profile workflow."""

import base64
import datetime as dt
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from profile import PROFILE, calendar, render, still
from unittest.mock import patch

import mochi
import motion
import stock

from pbj import sandwich

ROOT = Path(__file__).resolve().parent.parent
MOODS = {
    "curious": ([0, 2, 4, 10, 3, 7, 11], 12, {}),
    "focused": ([12, 4, 4, 6, 8, 2, 7], 5, {"reviews": 1}),
    "thrilled": ([25, 3, 6, 3, 5, 4, 9], 9, {}),
    "daydreaming": ([0, 0, 8, 1, 3, 0, 0], 6, {"repos": 1}),
    "napping": ([0, 0, 0, 0, 1, 0, 0], 1, {}),
}
NS = "{http://www.w3.org/2000/svg}"


def fixture(mood):
    week, month, kinds = MOODS[mood]
    end = dt.date(2026, month, 17)
    ordinary = [3, 9, 16, 7, 12, 0, 5, 18, 21, 9, 12]
    counts = week + [ordinary[i % len(ordinary)] for i in range(358)]
    # Match the visible numbers on the installed curious profile for an exact comparison.
    if mood == "curious":
        counts[-1] += 35
    return {
        "days": {(end - dt.timedelta(days=i)).isoformat(): n for i, n in enumerate(counts)},
        "kinds": kinds,
    }


def generate(data, directory, *args):
    path = directory / "fixture.json"
    path.write_text(json.dumps(data, indent=2))
    return subprocess.run(
        [sys.executable, "-B", "pbj/profile.py", str(path), "--out", str(directory), *args],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )


# Results from KushagraBharti/KushagraBharti@9c8dcc6 before any adaptation.
ORIGINAL = {
    "light": "805cbe1364eb54d7d240966ab26868f6937c719ed707b5d3f23ea8acc9a8b283",
    "dark": "ccd10b9e1b3e5470e58b142f4943685f853c3113416e44efc1026f6752ff5058",
}


class TestProfile(unittest.TestCase):
    def test_original_card(self):
        """The pinned renderer reproduces both installed Mochi files before the swap."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.json"
            path.write_text(json.dumps(fixture("curious")))
            state = mochi.read(*calendar(path, ""))
            for theme, digest in ORIGINAL.items():
                before = mochi.draw(state, theme, PROFILE)
                self.assertEqual(hashlib.sha256(before.encode()).hexdigest(), digest)

    def test_original_composition(self):
        """Keep the original typography, wardrobe cues, speech, lens, totals and layout."""
        for mood in MOODS:
            data = fixture(mood)
            days = {dt.date.fromisoformat(k): n for k, n in data["days"].items()}
            state = mochi.read(days, data["kinds"])
            for theme in ORIGINAL:
                with self.subTest(mood=mood, theme=theme):
                    baseline = mochi.draw(state, theme, PROFILE)
                    control = mochi.draw(
                        state, theme, PROFILE, portrait=lambda state, eyes: "[body]"
                    )
                    before, after = control.split("[body]")
                    self.assertTrue(baseline.startswith(before) and baseline.endswith(after))
                    swap = sandwich(
                        state, mochi.face(mochi.MOODS[mood], "glasses" in state["items"])[1]
                    )
                    svg = render(state, theme, PROFILE)
                    self.assertEqual(svg.count(swap), 1)
                    normalized = re.sub(r"<metadata>.*?</metadata>", "", svg, flags=re.DOTALL)
                    normalized = normalized.replace(
                        "PB&amp;J, a little sandwich,", "A small round creature beside the words", 1
                    )
                    # Under reduced motion only the portrait, its accessible
                    # description and our cache of the original paper can differ.
                    expected = stock.apply(control, mood, theme)
                    self.assertEqual(
                        still(normalized.replace(swap, "[body]")).strip(), still(expected).strip()
                    )

    def test_seasonal_motion(self):
        """Compile each mood with common, seasonal and pencil outfits."""
        for mood in MOODS:
            for items in (
                [],
                ["scarf", "glasses"],
                ["pencil", "scarf", "glasses"],
                ["witch"],
                ["beanie", "scarf"],
                ["party"],
            ):
                data = fixture(mood)
                days = {dt.date.fromisoformat(k): v for k, v in data["days"].items()}
                state = mochi.read(days, data["kinds"])
                state["items"] = items
                doc = render(state, "dark", PROFILE)
                style = ET.fromstring(doc).find(NS + "style").text
                self.assertEqual(style.count("{"), style.count("}"))
                keys = re.findall(r"@keyframes ([^ {]+)", style)
                self.assertEqual(len(keys), len(set(keys)))
                self.assertNotIn("@keyframes", still(doc))
                if mood != "napping":
                    self.assertIn("arc", keys)
                    self.assertIn("squint", keys)
                    self.assertIn("go", keys)
                    if "scarf" in items:
                        self.assertIn("wind", keys)
                else:
                    self.assertNotIn("go", keys)
                    self.assertIn("snooze", keys)
                if "pencil" in items and mochi.entrance(state) == "write":
                    self.assertIn("write", keys)
                self.assertEqual(motion.HOME[mochi.entrance(state)] == 0, mood == "napping")

    def check_embedded_assets(self, root, doc, mood, theme):
        """One local snapshot of the blank paper and one embedded font. Nothing remote."""
        artwork = list(root.iter(NS + "image"))
        self.assertEqual(len(artwork), 1)
        source = artwork[0].get("href")
        self.assertTrue(source.startswith("data:image/png;base64,"))
        layer = base64.b64decode(source.split(",", 1)[1], validate=True)
        self.assertEqual(layer, stock.name(mood, theme).read_bytes())
        self.assertEqual(layer[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(
            [int.from_bytes(layer[offset : offset + 4], "big") for offset in (16, 20)], [830, 260]
        )
        self.assertEqual(doc.count("href="), 1)
        self.assertNotRegex(
            doc, r"<(?:script|foreignObject|iframe|embed|object|audio|video)|\son\w+=|@import"
        )
        for url in re.findall(r"url\((.*?)\)", doc):
            if url.startswith("#"):
                continue
            self.assertTrue(url.startswith("data:font/woff2;base64,"))
            font = base64.b64decode(url.split(",", 1)[1], validate=True)
            self.assertEqual(font, (ROOT / "pbj" / "HankenGrotesk.woff2").read_bytes())

    def test_all_moods(self):
        moves = {
            "curious": "sweep",
            "focused": "scan",
            "thrilled": "hop",
            "daydreaming": "fade",
            "napping": "doze",
        }
        speech = {
            "curious": "ooh. 2 yesterday.",
            "focused": "12 today. shh.",
            "thrilled": "25 today! wow wow.",
            "daydreaming": "quiet. nice.",
        }
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            for mood, (week, _, _) in MOODS.items():
                with self.subTest(mood=mood):
                    data = fixture(mood)
                    run = generate(data, out)
                    self.assertEqual(run.returncode, 0, run.stderr)
                    self.assertIn("PB&J is " + mood, run.stdout)
                    for theme in ORIGINAL:
                        for suffix in ("", "-still"):
                            doc = (out / f"pbj-{theme}{suffix}.svg").read_text()
                            root = ET.fromstring(doc)
                            self.assertEqual(root.tag, NS + "svg")
                            self.assertEqual(root.get("viewBox"), "0 0 830 260")
                            self.assertIn(
                                "PB&J, a little sandwich, is " + mood, root.get("aria-label")
                            )
                            words = " ".join(
                                "".join(el.itertext()) for el in root.iter(NS + "text")
                            )
                            for phrase in (
                                *PROFILE.values(),
                                f"{sum(week)} this week",
                                f"{sum(data['days'].values()):,} this year",
                            ):
                                self.assertIn(phrase, words)
                            if mood in speech:
                                self.assertIn(speech[mood], words)
                            else:
                                self.assertNotIn('class="say"', doc)
                            self.check_embedded_assets(root, doc, mood, theme)
                            ids = [el.get("id") for el in root.iter() if el.get("id")]
                            self.assertEqual(len(ids), len(set(ids)))
                            self.assertTrue(set(re.findall(r"url\(#(.*?)\)", doc)).issubset(ids))
                            self.assertIn("sandwich", ids)
                            self.assertEqual(doc.count("@font-face"), 1)
                            self.assertIn("SIL OPEN FONT LICENSE", doc)
                            if suffix:
                                self.assertNotRegex(doc, r"@keyframes|animation[\s:-]")
                            else:
                                self.assertIn("prefers-reduced-motion:reduce", doc)
                                self.assertIn("@keyframes " + moves[mood] + "{", doc)
                                if mood != "napping":
                                    self.assertIn("@keyframes go{", doc)

    def test_user_text_is_escaped(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            run = generate(fixture("focused"), out, "--name", "Jo & Eli", "--fields", '"a" & <b>')
            self.assertEqual(run.returncode, 0, run.stderr)
            root = ET.parse(out / "pbj-light.svg").getroot()
            self.assertIn("Jo & Eli", root.get("aria-label"))
            self.assertIn('"a" & <b>', root.get("aria-label"))
            self.assertIsNone(root.find(".//" + NS + "b"))

    def test_wardrobe(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            for mood, items in zip(
                MOODS,
                (("scarf",), ("pencil", "glasses"), ("pencil",), ("party",), ("nightcap", "scarf")),
            ):
                result = generate(fixture(mood), out)
                for item in items:
                    self.assertIn(item, result.stdout)
            # Birth of a repository can coincide with a winter or a review.
            self.assertIn("party, scarf", generate(fixture("daydreaming"), out, "--south").stdout)
            self.assertNotIn("scarf", generate(fixture("curious"), out, "--south").stdout)
            days = [1, 0, 0, 0, 1, 2, 0] + [7] * 358
            for date, hat in ((dt.date(2026, 10, 31), "witch"), (dt.date(2026, 11, 1), "beanie")):
                data = {(date - dt.timedelta(days=i)).isoformat(): n for i, n in enumerate(days)}
                self.assertIn(hat, generate(data, out).stdout)

    def test_empty_year_and_zero_week(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            data = {day: 0 for day in fixture("napping")["days"]}
            result = generate(data, out)
            self.assertIn("napping", result.stdout)
            text = (out / "pbj-light.svg").read_text()
            self.assertIn("0 this year", text)
            self.assertNotIn("this week", text)

    def test_fixture_flag_and_repeatability(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            result = generate(fixture("focused"), out)
            self.assertEqual(result.returncode, 0, result.stderr)
            before = {f.name: f.read_bytes() for f in out.glob("*.svg")}
            self.assertEqual(len(before), 4)
            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "pbj/profile.py",
                    "--fixture",
                    str(out / "fixture.json"),
                    "--out",
                    str(out),
                ],
                cwd=ROOT,
                check=True,
                capture_output=True,
            )
            self.assertEqual(before, {f.name: f.read_bytes() for f in out.glob("*.svg")})

    def test_workflow_token_path_offline(self):
        values = list(fixture("focused")["days"].values())
        today = dt.datetime.now(dt.timezone.utc).date()
        records = [
            {"date": (today - dt.timedelta(days=i)).isoformat(), "contributionCount": n}
            for i, n in enumerate(values)
        ]
        response = {
            "data": {
                "user": {
                    "name": "Kushagra Bharti",
                    "contributionsCollection": {
                        "contributionCalendar": {"weeks": [{"contributionDays": records}]}
                    },
                    "week": {
                        "totalPullRequestReviewContributions": 1,
                        "totalRepositoryContributions": 0,
                    },
                }
            }
        }
        with (
            patch.dict(os.environ, {"GITHUB_TOKEN": "fixture-only"}),
            patch(
                "urllib.request.urlopen", return_value=io.BytesIO(json.dumps(response).encode())
            ) as request,
        ):
            days, kinds = calendar(None, "KushagraBharti")
            self.assertEqual(request.call_count, 1)
            self.assertEqual(request.call_args.args[0].full_url, "https://api.github.com/graphql")
        self.assertEqual(kinds, {"reviews": 1, "repos": 0})
        self.assertIn("glasses", mochi.read(days, kinds)["items"])

    def test_bad_calendars_preserve_art(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            path = out / "pbj-light.svg"
            path.write_text("existing")
            days = fixture("focused")["days"]
            for data in [
                {},
                dict(days, **{next(iter(days)): -1}),
                dict(days, **{next(iter(days)): True}),
                {k: v for i, (k, v) in enumerate(days.items()) if i != 16},
                {"days": days, "kinds": {"reviews": -1}},
            ]:
                self.assertNotEqual(generate(data, out).returncode, 0)
                self.assertEqual(path.read_text(), "existing")


if __name__ == "__main__":
    unittest.main()
