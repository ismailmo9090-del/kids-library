#!/usr/bin/env python3
"""Render a kids-library game to MP4 (autoplay bot plays, frame-stepped).

Zero Python dependencies: talks to headless Chromium over CDP with a tiny
stdlib WebSocket client, pipes frames to ffmpeg. Needs only:
  - Chromium or Chrome  (apt install chromium   |   or: pip install playwright
    && playwright install chromium  -- the cached browser is auto-detected)
  - ffmpeg              (apt install ffmpeg)

Examples:
  python3 tools/render_game.py abc-balloon-pop --seed 7 --out video.mp4
  python3 tools/render_game.py catch-the-fruit --seed 3 --seconds 30 \
      --bgm bgm/01-happy-playful/bgm-happy-001_carefree_kevin-macleod_cc-by.mp3
  python3 tools/render_game.py memory-match-animals --thumbnail thumb.png --at 8
  python3 tools/render_game.py dal-chawal-alag-karo --level 50   # levels 1..100, see games/levels.json
  python3 tools/render_game.py --verify-all          # autoplay check + thumbnails
  python3 tools/render_game.py --all --seconds 12    # preview MP4 of every game
"""
import argparse, base64, glob, hashlib, json, os, shutil, socket, struct
import subprocess, sys, time, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def find_chromium():
    env = os.environ.get("CHROME") or os.environ.get("CHROMIUM")
    cands = [env] if env else []
    for name in ("chromium", "chromium-browser", "google-chrome",
                 "google-chrome-stable", "chrome"):
        p = shutil.which(name)
        if p:
            cands.append(p)
    for pat in ("~/.cache/ms-playwright/chromium-*/chrome-linux64/chrome",
                "~/.cache/ms-playwright/chromium_headless_shell-*/"
                "chrome-headless-shell-linux64/chrome-headless-shell",
                "~/snap/chromium/common/chromium/chrome"):
        cands += sorted(glob.glob(os.path.expanduser(pat)), reverse=True)
    for c in cands:
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    return None


class WS:
    """Minimal RFC6455 client (text frames, fragmentation, ping/pong)."""
    def __init__(self, url):
        u = urllib.parse.urlparse(url)
        self.sock = socket.create_connection((u.hostname, u.port), timeout=30)
        key = base64.b64encode(os.urandom(16)).decode()
        path = u.path + ("?" + u.query if u.query else "")
        req = (f"GET {path} HTTP/1.1\r\nHost: {u.hostname}:{u.port}\r\n"
               "Upgrade: websocket\r\nConnection: Upgrade\r\n"
               f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n")
        self.sock.sendall(req.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise IOError("websocket handshake failed")
            buf += chunk
        head, self.buf = buf.split(b"\r\n\r\n", 1)
        if b" 101" not in head.split(b"\r\n")[0]:
            raise IOError("websocket handshake rejected: " + head[:200].decode(errors="replace"))

    def _send_frame(self, opcode, payload):
        mask = os.urandom(4)
        n = len(payload)
        if n < 126:
            hdr = struct.pack("BB", 0x80 | opcode, 0x80 | n)
        elif n < 65536:
            hdr = struct.pack("!BBH", 0x80 | opcode, 0x80 | 126, n)
        else:
            hdr = struct.pack("!BBQ", 0x80 | opcode, 0x80 | 127, n)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(hdr + mask + masked)

    def send(self, text):
        self._send_frame(1, text.encode())

    def _read_exact(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(262144)
            if not chunk:
                raise IOError("websocket closed")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def recv(self):
        payload = b""
        while True:
            b0, b1 = self._read_exact(2)
            fin, opcode = b0 & 0x80, b0 & 0x0F
            n = b1 & 0x7F
            if n == 126:
                n = struct.unpack("!H", self._read_exact(2))[0]
            elif n == 127:
                n = struct.unpack("!Q", self._read_exact(8))[0]
            data = self._read_exact(n) if n else b""
            if opcode == 9:            # ping -> pong
                self._send_frame(10, data)
                continue
            if opcode == 8:
                raise IOError("websocket closed by browser")
            payload += data
            if fin:
                return payload.decode(errors="replace")

    def close(self):
        try:
            self._send_frame(8, b"")
            self.sock.close()
        except Exception:
            pass


class Browser:
    def __init__(self, extra_args=None):
        exe = find_chromium()
        if not exe:
            sys.exit("Chromium/Chrome not found. Install: apt install chromium\n"
                     "or: pip install playwright && playwright install chromium\n"
                     "or set CHROME=/path/to/chrome")
        self.profile_dir = os.path.join("/tmp", f"kids-chrome-{os.getpid()}")
        self.proc = subprocess.Popen(
            [exe, "--headless=new", "--disable-gpu", "--no-sandbox",
             "--hide-scrollbars", "--mute-audio", "--window-size=1280,720",
             "--remote-debugging-port=0"] + (extra_args or []) + [
             "--user-data-dir=" + self.profile_dir, "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        ws_url = None
        deadline = time.time() + 30
        while time.time() < deadline:
            line = self.proc.stderr.readline()
            if not line:
                break
            if "DevTools listening on " in line:
                ws_url = line.split("DevTools listening on ", 1)[1].strip()
                break
        if not ws_url:
            self.proc.kill()
            sys.exit("Chromium did not start DevTools endpoint")
        # Browser-level endpoint -> create a target, then talk to the page.
        self.ws = WS(ws_url)
        self._id = 0
        self.events = []
        self.console_errors = []
        target = self.call("Target.createTarget", {"url": "about:blank"})
        attach = self.call("Target.attachToTarget",
                           {"targetId": target["targetId"], "flatten": True})
        self.session = attach["sessionId"]
        self.call("Page.enable", session=True)
        self.call("Runtime.enable", session=True)
        self.call("Log.enable", session=True)
        self.call("Emulation.setDeviceMetricsOverride",
                  {"width": 1280, "height": 720, "deviceScaleFactor": 1,
                   "mobile": False}, session=True)

    def _on_event(self, msg):
        m = msg.get("method", "")
        if m == "Runtime.exceptionThrown":
            d = msg["params"]["exceptionDetails"]
            self.console_errors.append(
                d.get("exception", {}).get("description") or d.get("text", "exception"))
        elif m == "Runtime.consoleAPICalled" and msg["params"].get("type") == "error":
            self.console_errors.append(" ".join(
                str(a.get("value", a.get("description", "")))
                for a in msg["params"].get("args", [])))
        elif m == "Log.entryAdded" and msg["params"]["entry"].get("level") == "error":
            txt = msg["params"]["entry"].get("text", "")
            if "favicon" not in txt:
                self.console_errors.append(txt)

    def call(self, method, params=None, session=False):
        self._id += 1
        mid = self._id
        msg = {"id": mid, "method": method, "params": params or {}}
        if session:
            msg["sessionId"] = self.session
        self.ws.send(json.dumps(msg))
        while True:
            resp = json.loads(self.ws.recv())
            if resp.get("id") == mid:
                if "error" in resp:
                    raise RuntimeError(f"{method}: {resp['error']}")
                return resp.get("result", {})
            self._on_event(resp)

    def evaluate(self, expr):
        r = self.call("Runtime.evaluate",
                      {"expression": expr, "returnByValue": True}, session=True)
        if r.get("exceptionDetails"):
            raise RuntimeError(str(r["exceptionDetails"])[:500])
        return r.get("result", {}).get("value")

    def open_game(self, slug, seed=123, speed=1, theme='', palette='', lang='', level=1):
        path = os.path.join(ROOT, "games", slug, "index.html")
        if not os.path.isfile(path):
            sys.exit(f"game not found: games/{slug}/index.html")
        url = ("file://" + urllib.parse.quote(path) +
               f"?autoplay=1&render=1&seed={seed}&speed={speed}"
               + (f"&theme={theme}" if theme else "")
               + (f"&palette={palette}" if palette else "")
               + (f"&lang={lang}" if lang else "")
               + f"&level={level}")
        self.console_errors = []
        self.call("Page.navigate", {"url": url}, session=True)
        for _ in range(100):
            time.sleep(0.1)
            try:
                if self.evaluate("!!(window.__kidsGame && window.__kidsGame.ready)"):
                    # let fonts/images settle, then reset is unnecessary:
                    # game time only advances via step() in render mode.
                    time.sleep(0.35)
                    return
            except Exception:
                pass
        sys.exit(f"{slug}: game did not become ready")

    def step(self, ms):
        return json.loads(self.evaluate(
            f"window.__kidsGame.step({ms}); JSON.stringify(window.__kidsGame.state)"))

    def screenshot(self, fmt="jpeg", quality=88):
        params = {"format": fmt, "captureBeyondViewport": False}
        if fmt == "jpeg":
            params["quality"] = quality
        r = self.call("Page.captureScreenshot", params, session=True)
        return base64.b64decode(r["data"])

    def close(self):
        try:
            self.ws.close()
        finally:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=5)
            except Exception:
                self.proc.kill()
            shutil.rmtree(getattr(self, "profile_dir", ""), ignore_errors=True)


def list_games():
    gdir = os.path.join(ROOT, "games")
    return sorted(d for d in os.listdir(gdir)
                  if os.path.isfile(os.path.join(gdir, d, "index.html")))


def render(slug, seed=123, seconds=0, fps=30, bgm=None, out=None, speed=1,
           browser=None, theme='', palette='', lang='', level=1):
    own = browser is None
    br = browser or Browser()
    try:
        br.open_game(slug, seed, speed, theme, palette, lang, level)
        out = out or os.path.join(ROOT, "examples", "games", f"{slug}-seed{seed}.mp4")
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        max_seconds = seconds if seconds else 65
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "image2pipe",
               "-framerate", str(fps), "-i", "-"]
        if bgm:
            bgm_path = bgm if os.path.isabs(bgm) else os.path.join(ROOT, bgm)
            cmd += ["-stream_loop", "-1", "-i", bgm_path]
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                "-pix_fmt", "yuv420p", "-r", str(fps)]
        if bgm:
            cmd += ["-filter:a", "volume=0.16,afade=t=out:st="
                    f"{max(1, (seconds or 30) - 2)}:d=2",
                    "-c:a", "aac", "-b:a", "128k", "-shortest"]
        cmd.append(out)
        ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        frame_ms = 1000.0 / fps
        frames, done_at = 0, None
        try:
            while frames / fps < max_seconds:
                state = br.step(frame_ms)
                ff.stdin.write(br.screenshot("jpeg", 88))
                frames += 1
                if state.get("done") and done_at is None:
                    done_at = frames / fps
                if not seconds and done_at and frames / fps >= done_at + 2.5:
                    break
        finally:
            ff.stdin.close()
            ff.wait()
        dur = frames / fps
        size = os.path.getsize(out) / 1e6
        print(f"{slug}: {dur:.1f}s, {frames} frames, done_at="
              f"{done_at if done_at is None else round(done_at,1)}s, "
              f"{size:.2f} MB -> {out}")
        if br.console_errors:
            print(f"  console errors: {br.console_errors[:3]}")
        return {"slug": slug, "duration": dur, "done_at": done_at,
                "size_mb": size, "out": out, "errors": list(br.console_errors)}
    finally:
        if own:
            br.close()


def thumbnail(slug, seed=123, at=8, out=None, browser=None, theme='', palette='', lang='', level=1):
    own = browser is None
    br = browser or Browser()
    try:
        br.open_game(slug, seed, 1, theme, palette, lang, level)
        t = 0.0
        while t < at * 1000:
            br.step(250)
            t += 250
        out = out or os.path.join(ROOT, "games", slug, "thumbnail.png")
        with open(out, "wb") as f:
            f.write(br.screenshot("png"))
        print(f"{slug}: thumbnail at {at}s -> {out} "
              f"({os.path.getsize(out)//1024} KB)")
        return out
    finally:
        if own:
            br.close()


def verify_all(seed=123, thumb_at=8, make_thumbs=True, theme='', lang='', level=1):
    br = Browser()
    results = []
    try:
        for slug in list_games():
            br.open_game(slug, seed, 1, theme, '', lang, level)
            t, state, thumb = 0.0, {}, None
            while t < 55000:
                state = br.step(250)
                t += 250
                if make_thumbs and thumb is None and t >= thumb_at * 1000:
                    thumb = os.path.join(ROOT, "games", slug, "thumbnail.png")
                    with open(thumb, "wb") as f:
                        f.write(br.screenshot("png"))
                if state.get("done"):
                    break
            ok = bool(state.get("done")) and not br.console_errors
            results.append({"slug": slug, "done": bool(state.get("done")),
                            "seconds": round(t / 1000, 1),
                            "score": state.get("score"),
                            "total": state.get("total"),
                            "errors": list(br.console_errors), "ok": ok})
            print(f"{'OK ' if ok else 'FAIL'} {slug}: done={state.get('done')} "
                  f"at {t/1000:.1f}s score={state.get('score')}/{state.get('total')} "
                  f"errors={br.console_errors[:2]}")
    finally:
        br.close()
    return results


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("game", nargs="?", help="game slug, e.g. abc-balloon-pop")
    ap.add_argument("--seed", type=int, default=123)
    ap.add_argument("--seconds", type=float, default=0,
                    help="fixed length; 0 = until celebration + 2.5s")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--speed", type=float, default=1)
    ap.add_argument("--bgm", help="repo-relative BGM mp3 to mux (ducked low)")
    ap.add_argument("--out")
    ap.add_argument("--thumbnail", action="store_true")
    ap.add_argument("--at", type=float, default=8, help="thumbnail time (s)")
    ap.add_argument("--theme", default="", help="jungle|underwater|space-stars|farm|beach|snow|candy|rainbow|classroom|city-road|sunset|night|park|desert|mountain|festival")
    ap.add_argument("--palette", default="")
    ap.add_argument("--lang", default="", choices=["", "en", "hi", "hinglish"])
    def level_type(v):
        n = int(v)
        if not 1 <= n <= 100:
            raise argparse.ArgumentTypeError(f"level must be 1..100, got {n}")
        return n
    ap.add_argument("--level", type=level_type, default=None,
                    help="1..100 (tier 1: 1-34, tier 2: 35-67, tier 3: 68-100); "
                         "with --preset, overrides the preset's level")
    ap.add_argument("--preset", help="game:n from games/presets.json, e.g. abc-balloon-pop:7")
    ap.add_argument("--presets", help="batch game:a-b, e.g. abc-balloon-pop:1-5")
    ap.add_argument("--all", action="store_true", help="render preview of every game")
    ap.add_argument("--verify-all", action="store_true",
                    help="autoplay-check every game + write thumbnails")
    a = ap.parse_args()
    level = a.level if a.level is not None else 1
    if a.verify_all:
        res = verify_all(a.seed, a.at, theme=a.theme, lang=a.lang, level=level)
        bad = [r for r in res if not r["ok"]]
        print(f"\n{len(res)-len(bad)}/{len(res)} games OK")
        return 1 if bad else 0
    if a.all:
        br = Browser()
        try:
            for slug in list_games():
                render(slug, a.seed, a.seconds or 12, a.fps, a.bgm,
                       os.path.join(ROOT, "examples", "games",
                                    f"{slug}-preview.mp4"), a.speed, br)
        finally:
            br.close()
        return 0
    if a.preset or a.presets:
        spec = a.preset or a.presets
        slug, rng = spec.rsplit(":",1)
        lo, hi = (int(rng), int(rng)) if "-" not in rng else (int(rng.split("-")[0]), int(rng.split("-")[1]))
        presets = {p["id"]: p for p in json.load(open(os.path.join(ROOT,"games","presets.json")))}
        br = Browser()
        try:
            for n in range(lo, hi+1):
                pr = presets[f"{slug}:{n}"]
                pr_level = pr["level"]
                if a.level is not None and a.level != pr_level:
                    print(f"note: --level {a.level} overrides preset level {pr_level}")
                    pr_level = a.level
                print("preset", pr["id"], pr["theme"], pr["lang"], "level", pr_level, "|", pr["title_hinglish"])
                render(slug, pr["seed"], a.seconds, a.fps, pr["bgm"],
                       a.out if lo==hi and a.out else os.path.join(ROOT,"examples","games",f"{slug}-preset{n}-{pr['theme']}.mp4"),
                       a.speed, br, pr["theme"], pr["palette"], pr["lang"], pr_level)
        finally:
            br.close()
        return 0
    if not a.game:
        ap.print_help()
        print("\nGames:", ", ".join(list_games()))
        return 2
    if a.thumbnail:
        thumbnail(a.game, a.seed, a.at, a.out, theme=a.theme, palette=a.palette, lang=a.lang, level=level)
    else:
        render(a.game, a.seed, a.seconds, a.fps, a.bgm, a.out, a.speed, theme=a.theme, palette=a.palette, lang=a.lang, level=level)
    return 0


if __name__ == "__main__":
    sys.exit(main())
