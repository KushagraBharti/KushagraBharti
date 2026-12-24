# PB&J on Kushagra’s profile

This version keeps [Soham Daga’s Mochi](https://github.com/sohamd22/mochi-github/tree/50eeec2f033252728b271a78f799b10d6996973a) as the foundation. A little triangular sandwich replaces the round character. The original type, profile copy, mood rules, dialogue, totals and wardrobe stay in place.

## Render

Run these from the repository root with Python 3.10 or later. Rendering and the fixture tests use only the standard library.

```sh
python3 -B pbj/test_profile.py -v
python3 -B pbj/profile.py --user KushagraBharti --out preview
```

The generator uses the public contributions page by default. In the proposed workflow, the built-in GitHub token also makes the past week’s review and repository counts available for glasses and party hats. Incomplete calendars fail before the generator writes any SVGs.

To reproduce the review package offline, run this from its `Profile` directory.

```sh
python3 -B pbj/profile.py --fixture ../Fixtures/curious.json --out preview
```

An offline calendar can be an object mapping ISO dates to daily counts, or an object with `days` and optional `kinds` for `reviews` and `repos`. Supply at least 300 consecutive dates. The last date is the day being rendered. The preview flags `--mood` and `--items` are optional overrides. The five example calendars trigger the moods through the standard activity rules.

## What moves

- **Curious** inspects the name, doubles back to check the last letter and looks up at the question mark.
- **Focused** uses the pencil to draw the name, tucks it away, reads two lines and nods.
- **Thrilled** skips across the lettering, then lands one big hop and a smaller one.
- **Daydreaming** drifts across the name, gazes upward and nearly nods off.
- **Napping** sleeps through the entrance. A slow breath rocks the cap and lifts the scarf.

The card is an 830 × 260 standalone SVG with CSS keyframes. There are no scripts or remote resources in the artwork. The master images respond to reduced motion directly. The README also selects dedicated still files so a static frame works when a browser does not pass that preference to an image.

## Source

- `profile.py` handles calendars and emits the four files used by the README.
- `pbj.py` draws the sandwich and fits the original eyes, scarf, pencil and hats.
- `motion.py` times the name interaction, flight, landing and each mood’s idle loop. Horizontal travel and vertical lift have separate timing. The eyes, scarf and filling have their own movement.
- `mochi.py` adapts [the pinned renderer](https://github.com/sohamd22/mochi-github/blob/50eeec2f033252728b271a78f799b10d6996973a/card.py) with hooks for the drawing, motion and scarf tail. With those hooks disabled, the tests reproduce the original installed card in both themes.
- `paper/` holds only the ten blank washes rendered from that code. The SVG embeds the matching wash and uses a small repeating procedural grain. The browser can reuse the paper while it draws the moving vector art. No personal images are used.
- `LICENSE` covers the upstream MIT code. The embedded Hanken Grotesk font is distributed under `OFL.txt`. Each SVG carries both notices.

## Browser checks

The optional browser tests require Playwright and Chromium. With that environment available, run `python3 -B pbj/check_readme.py --save snapshots` to check the actual README picture markup locally at 830 and 360 px, with both color schemes and motion settings. The command also exports ten 2490 × 780 PNGs. To regenerate the blank washes after editing the paper code, run `python3 -B pbj/stock.py`.

The workflow runs every six hours and also supports manual refreshes. It runs fixture checks before generating the images and commits only the four changed artwork files.
