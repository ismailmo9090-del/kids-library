#!/usr/bin/env python3
"""Render a short autoplay preview MP4 of every game (for compilations).

  python3 tools/render_all_games.py                 # 12s preview each
  python3 tools/render_all_games.py --seconds 30 --seed 7
Output: examples/games/<slug>-preview.mp4
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_game as rg


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=123)
    ap.add_argument("--seconds", type=float, default=12)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--theme",default="")
    ap.add_argument("--lang",default="")
    ap.add_argument("--level",type=int,default=1)
    ap.add_argument("--bgm", help="repo-relative BGM mp3 for every preview")
    a = ap.parse_args()
    br = rg.Browser()
    try:
        for slug in rg.list_games():
            rg.render(slug, a.seed, a.seconds, a.fps, a.bgm,
                      os.path.join(rg.ROOT, "examples", "games",
                                   f"{slug}-preview.mp4"), 1, br, theme=a.theme, lang=a.lang, level=a.level)
    finally:
        br.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
