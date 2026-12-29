#!/usr/bin/env python3
"""Make a kids slideshow MP4 from images + BGM (+ optional SFX at start).

Examples:
  python3 tools/slideshow.py --images assets/cards/alphabet/card-a.png \
      assets/cards/alphabet/card-b.png --seconds 3 \
      --bgm bgm/02-learning-abc-numbers/bgm-learning-001_wallpaper_kevin-macleod_cc-by.mp3 \
      --out examples/slideshow.mp4
  python3 tools/slideshow.py --folder assets/cards/numbers --seconds 2.5 \
      --bgm <bgm.mp3> --sfx <ding.mp3> --out /tmp/numbers.mp4

Needs ffmpeg on PATH (see AGENT-TOOLS.md). BGM is looped/trimmed to the
video length and kept low (default volume 0.18) so voice/SFX stay clear.
Images are fitted to 1280x720. Remember: CC BY BGM credit goes in the
video description (ATTRIBUTIONS.md).
"""
import argparse, glob, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def resolve(p):
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--images", nargs="*", default=[])
    ap.add_argument("--folder", default="", help="folder of PNG/JPG/WebP images (sorted)")
    ap.add_argument("--seconds", type=float, default=3.0, help="seconds per image")
    ap.add_argument("--bgm", default="")
    ap.add_argument("--sfx", default="", help="optional SFX played at the start")
    ap.add_argument("--bgm-volume", type=float, default=0.18)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    images = [resolve(p) for p in args.images]
    if args.folder:
        folder = resolve(args.folder)
        for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp"):
            images += sorted(glob.glob(os.path.join(folder, ext)))
        images = sorted(set(images))
    images = [p for p in images if os.path.exists(p)]
    if not images:
        sys.exit("Koi image nahi mili. --images ya --folder do.")
    if args.bgm and not os.path.exists(resolve(args.bgm)):
        sys.exit(f"BGM nahi mila: {args.bgm}")

    total = args.seconds * len(images)
    out = resolve(args.out)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)

    with tempfile.TemporaryDirectory() as td:
        listfile = os.path.join(td, "list.txt")
        with open(listfile, "w") as f:
            for p in images:
                f.write(f"file '{p}'\nduration {args.seconds}\n")
            f.write(f"file '{images[-1]}'\n")  # concat demuxer needs last repeated

        cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", listfile]
        filters = []
        if args.bgm:
            cmd += ["-stream_loop", "-1", "-i", resolve(args.bgm)]
        if args.sfx:
            cmd += ["-i", resolve(args.sfx)]

        vf = ("scale=1280:720:force_original_aspect_ratio=decrease,"
              "pad=1280:720:(ow-iw)/2:(oh-ih)/2:white,format=yuv420p,fps=30")
        if args.bgm and args.sfx:
            filters.append(f"[1:a]volume={args.bgm_volume}[bgm]")
            filters.append("[2:a]volume=0.9[sfx]")
            filters.append("[bgm][sfx]amix=inputs=2:duration=first:dropout_transition=0[a]")
            amap = "[a]"
        elif args.bgm:
            filters.append(f"[1:a]volume={args.bgm_volume}[a]")
            amap = "[a]"
        elif args.sfx:
            amap = "1:a"
        else:
            amap = None

        cmd += ["-vf", vf]
        if filters:
            cmd += ["-filter_complex", ";".join(filters)]
        cmd += ["-map", "0:v"]
        if amap:
            cmd += ["-map", amap, "-c:a", "aac", "-b:a", "160k"]
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                "-t", str(total), "-movflags", "+faststart", out]

        print("Running:", " ".join(cmd))
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stderr[-3000:])
            sys.exit("ffmpeg fail ho gaya (upar error dekho).")
    print(f"Saved {out} ({len(images)} images x {args.seconds}s = {total}s, "
          f"{os.path.getsize(out)//1024} KB)")


if __name__ == "__main__":
    main()
