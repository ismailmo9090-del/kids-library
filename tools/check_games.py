#!/usr/bin/env python3
"""Regression guard for kids-library games.

Fails (exit 1) if any game, while autoplaying headlessly:
  - shows a cartoon SVG/emoji hero image (assets/icons/*.svg) that is not
    on the explicit allowlist below,
  - shows a hand/finger/face/body-part SVG at all (never allowed),
  - has a broken <img> (naturalWidth 0 after load),
  - logs console errors, or
  - does not finish autoplay with full score within the time cap.

Usage:
  python3 tools/check_games.py              # all 59 games
  python3 tools/check_games.py shape-sorter # one game
  python3 tools/check_games.py --level 100  # spot-check hard tier
  python3 tools/check_games.py --static     # source-only scan, no browser

Allowlist entries are (game, icon-name-substring, reason). Keep it tiny:
realistic render/sprite first, SVG only when no asset exists AND it is
not a hand/face/body part.
"""
import argparse, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from render_game import Browser, list_games  # noqa: E402

# (game or '*', substring of the svg path, reason)
SVG_ALLOWLIST = [
    # filled in only after audit; empty means zero cartoon SVG heroes
]

BANNED_BODY = re.compile(
    r"(hand|finger|thumb|face|eye|ear|nose|mouth|tongue|foot|arm|brain|tooth)",
    re.I)

EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF]")  # pictographs, not \u2605 stars


def allowed(slug, src):
    return any((g in ("*", slug)) and sub in src
               for g, sub, _why in SVG_ALLOWLIST)


def static_scan(slugs):
    """Source scan: banned body/hand SVG references + emoji in game HTML."""
    problems = []
    for slug in slugs:
        path = os.path.join(ROOT, "games", slug, "index.html")
        src = open(path, encoding="utf-8").read()
        for m in re.finditer(r"icon:'([^']+)'|icon:\"([^\"]+)\"", src):
            name = m.group(1) or m.group(2)
            if BANNED_BODY.search(name) and not any(
                    ok in name for ok in ("hand-saw", "handbag", "handheld",
                                          "handball", "toothbrush", "teddy")):
                problems.append(f"{slug}: banned body/hand icon '{name}'")
        # emoji as visible hero text (stripEmoji hides most; still flag)
        body = re.sub(r"<!--.*?-->", "", src, flags=re.S)
        for m in EMOJI_RE.finditer(body):
            problems.append(f"{slug}: emoji in source U+{ord(m.group()):04X}")
            break
    return problems


COLLECT_JS = """JSON.stringify({
  imgs: [...document.images].map(i => ({
    src: i.getAttribute('src') || '',
    broken: i.complete && i.naturalWidth === 0,
    w: Math.round(i.getBoundingClientRect().width),
    alt: i.alt || ''
  })),
  state: window.__kidsGame ? window.__kidsGame.state : null
})"""


def runtime_audit(slugs, level=1, seed=7, cap_ms=75000):
    br = Browser()
    report = {}
    try:
        for slug in slugs:
            br.open_game(slug, seed, 1, "", "", "", level)
            seen_svg, broken, t, state = {}, set(), 0, {}
            while t < cap_ms:
                state = br.step(250)
                t += 250
                data = json.loads(br.evaluate(COLLECT_JS))
                for im in data["imgs"]:
                    if im["src"].endswith(".svg") and im["w"] >= 40:
                        seen_svg[im["src"]] = max(seen_svg.get(im["src"], 0),
                                                   im["w"])
                    if im["broken"] and im["src"]:
                        broken.add(im["src"])
                if state.get("done"):
                    break
            svg_bad = {s: w for s, w in seen_svg.items()
                       if not allowed(slug, s)}
            report[slug] = {
                "done": bool(state.get("done")),
                "score": state.get("score"), "total": state.get("total"),
                "seconds": round(t / 1000, 1),
                "svg_heroes": svg_bad,
                "broken": sorted(broken),
                "errors": list(br.console_errors),
            }
            flag = "OK " if (report[slug]["done"] and not svg_bad
                             and not broken
                             and not br.console_errors) else "FAIL"
            print(f"{flag} {slug}: done={report[slug]['done']} "
                  f"{report[slug]['score']}/{report[slug]['total']} "
                  f"svg={list(svg_bad)} broken={sorted(broken)} "
                  f"errors={br.console_errors[:2]}")
    finally:
        br.close()
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("games", nargs="*", help="slugs (default: all)")
    ap.add_argument("--level", type=int, default=1)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--static", action="store_true")
    ap.add_argument("--json", help="write full report JSON here")
    a = ap.parse_args()
    slugs = a.games or list_games()
    problems = static_scan(slugs)
    for p in problems:
        print("STATIC FAIL", p)
    if a.static:
        return 1 if problems else 0
    report = runtime_audit(slugs, a.level, a.seed)
    if a.json:
        json.dump(report, open(a.json, "w"), indent=1)
    bad = [s for s, r in report.items()
           if not r["done"] or r["svg_heroes"] or r["broken"] or r["errors"]
           or r["score"] != r["total"]]
    print(f"\n{len(slugs) - len(bad)}/{len(slugs)} games clean; "
          f"static problems: {len(problems)}")
    return 1 if (bad or problems) else 0


if __name__ == "__main__":
    sys.exit(main())
