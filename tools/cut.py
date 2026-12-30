#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Narration units + panels -> the finished episode (1920x1080, 25 fps).

    ../historedia-ai/video/.venv/bin/python tools/cut.py foundation ep1 --voice studio/voice/ep1
        [--only-timeline]   just print the timeline (panel starts, total length)
        [--panels 1-01,1-04] render only these panel clips (to look at overlays), no final mux
        [--panels 1-01 --join] after redrawing a panel: render it again, keep the other clips, write the whole episode

Needs Pillow + numpy + soundfile (historedia's video venv has them); ffmpeg from Homebrew (no drawtext/libass,
so every piece of screen text is a Pillow-drawn PNG overlaid with ffmpeg).

On screen, per PROJECT.md §6.5, only: narration subtitles (with the §7 English first-mention gloss), the
coordinate caption, term cards. Panels get a slow Ken Burns move. Narration: one wav per unit (tools/narration.py),
leading/trailing silence trimmed, joined with each unit's pause. A new panel appears as the pause before its
first line begins; a panel that switches mid-sentence switches at the proportional character position.
Output: out/<work>/<ep>-<date>.mp4 (+ .srt). Work files: studio/cut/<ep>/.
"""
import argparse, concurrent.futures as cf, datetime, json, os, re, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W, H, FPS, SR = 1920, 1080, 25, 24000
FONT = "/System/Library/Fonts/Hiragino Sans GB.ttc"
BOLD, REG = 2, 0                    # font indexes: W6, W3
TAIL = 3.0                          # hold on the last panel after the last line
SILENT_END = 6.5                      # hold for a last panel without narration (5 s + the 1.5 s fade)
SUB_MAX = 22                        # subtitle chunk length in spoken characters


def font(size, bold=True):
    return ImageFont.truetype(FONT, size, index=BOLD if bold else REG)


def run(cmd):
    subprocess.run(cmd, check=True)


# ---------- audio ----------
def trimmed(path, thresh_db=-42, keep=0.06):
    a, sr = sf.read(path, dtype="float32")
    if a.ndim > 1:
        a = a.mean(axis=1)
    assert sr == SR, (path, sr)
    lvl = 10 ** (thresh_db / 20)
    idx = np.where(np.abs(a) > lvl)[0]
    if len(idx) == 0:
        return a
    k = int(keep * SR)
    return a[max(0, idx[0] - k): min(len(a), idx[-1] + k)]


GAP = {"、": 0.15, "，": 0.24, "：": 0.30, "；": 0.34, "—": 0.34, "。": 0.34, "？": 0.34, "！": 0.34}   # longest pause kept, seconds
GAP_NONE = 0.09                     # a pause the voice made up, where the text has no punctuation


def tighten(a, text, thresh_db=-42, shortest=0.15):
    """--tight: shorten the pauses inside one clip. Qwen3-TTS reads every sentence as a performance on its own: it stretches
    commas and pauses where there is none. Each silent run is matched to the punctuation nearest its place in the text."""
    h = SR // 100
    quiet = np.array([np.abs(a[i:i + h]).max() for i in range(0, len(a), h)]) < 10 ** (thresh_db / 20)
    runs, c = [], 0
    for k, q in enumerate(list(quiet) + [False]):
        if q:
            c += 1
        else:
            if c >= shortest * 100 and k - c > 7 and k < len(quiet) - 7:      # leading / trailing room is not a pause
                runs.append((k - c, k))
            c = 0
    if not runs:
        return a
    marks, n = [], 0
    for ch in text.rstrip("。？！"):
        if ch in GAP:
            if not marks or marks[-1][0] != n:
                marks.append((n, GAP[ch]))
        elif re.match(r"\w", ch):
            n += 1
    voiced = np.cumsum(~quiet)
    pos = [voiced[r[0]] / voiced[-1] * n for r in runs]
    # in-order matching, a run or a mark may stay single; a match costs its distance in characters
    MISS = 1.6
    cost = np.zeros((len(runs) + 1, len(marks) + 1)); cost[:, 0] = MISS * np.arange(len(runs) + 1); cost[0, :] = MISS * np.arange(len(marks) + 1)
    for i in range(1, len(runs) + 1):
        for j in range(1, len(marks) + 1):
            cost[i, j] = min(cost[i - 1, j] + MISS, cost[i, j - 1] + MISS, cost[i - 1, j - 1] + abs(pos[i - 1] - marks[j - 1][0]))
    cap = [GAP_NONE] * len(runs); i, j = len(runs), len(marks)
    while i and j:
        if cost[i, j] == cost[i - 1, j] + MISS:
            i -= 1
        elif cost[i, j] == cost[i, j - 1] + MISS:
            j -= 1
        else:
            cap[i - 1] = marks[j - 1][1]; i -= 1; j -= 1
    out, at = [], 0
    for (r0, r1), c in zip(runs, cap):
        cut_n = (r1 - r0) * h - int(c * SR)
        if cut_n <= 0:
            continue
        m = r0 * h + int(c * SR / 2)            # drop the middle of the silence, keep both edges
        out.append(a[at:m]); at = m + cut_n
    return np.concatenate(out + [a[at:]])


def tight_pause(p):
    """sentence gap 0.35 -> 0.25 s, new paragraph / panel 0.95 -> 0.70 s; beats written in the script keep their seconds"""
    return p - 0.10 if p < 0.5 else p - 0.25


# ---------- subtitles ----------
def chunks(sub):
    """split a subtitle line at pauses into pieces of <= SUB_MAX spoken characters"""
    parts = [p for p in re.split(r"(?<=[，；：、])|(?<=——)", sub) if p]
    out, cur = [], ""
    spoken = lambda s: len(re.sub(r"（[A-Za-z《][^）]*）", "", s))   # glosses are not spoken
    for p in parts:
        if cur and spoken(cur + p) > SUB_MAX:
            out.append(cur); cur = p
        else:
            cur += p
    if cur:
        out.append(cur)
    clean = [re.sub(r"[。，；：、]+$", "", c).strip() for c in out]
    return [(c, max(1, spoken(c))) for c in clean if c]


def draw_text_png(path, lines, size, y, bold=True, align="center", x=None, box=None, colors=None):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = font(size, bold)
    if box:
        d.rounded_rectangle(box, radius=14, fill=(10, 16, 20, 205))
    yy = y
    for i, ln in enumerate(lines):
        w = d.textlength(ln, font=f)
        xx = (W - w) / 2 if align == "center" else x
        col = (colors[i] if colors else (255, 255, 255))
        d.text((xx, yy), ln, font=f, fill=col, stroke_width=max(2, size // 12), stroke_fill=(0, 0, 0))
        yy += int(size * 1.35)
    im.save(path)


def wrap(text, f, maxw):
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    # break between CJK characters or whole Latin words, never inside a word; a （gloss） that
    # fits on one line moves down whole instead of being split
    toks = []
    for g in re.findall(r"（[^）]*）|[^（]+|（", text):
        if g.startswith("（") and g.endswith("）") and d.textlength(g, font=f) <= maxw:
            toks.append(g)
        else:
            toks += re.findall(r"[A-Za-z0-9.'’\-]+\s*|.", g)
    lines, cur = [], ""
    for tk in toks:
        if d.textlength(cur + tk, font=f) > maxw and cur:
            lines.append(cur.rstrip()); cur = tk.lstrip()
        else:
            cur += tk
    return lines + [cur]


def sub_png(path, text):
    f = font(46)
    lines = wrap(text, f, 1640)
    y = H - 70 - int(46 * 1.35) * len(lines)
    draw_text_png(path, lines, 46, y)


def card_png(path, title, lines):
    """term card, top-left"""
    ft, fl = font(40), font(32, bold=False)
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w = max([d.textlength(title, font=ft)] + [d.textlength(l, font=fl) for l in lines]) + 64
    h = 40 + 56 + 48 * len(lines) + 16
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((60, 60, 60 + w, 60 + h), radius=14, fill=(12, 20, 24, 215), outline=(63, 179, 176), width=3)
    dd.text((92, 84), title, font=ft, fill=(240, 200, 120))
    for i, l in enumerate(lines):
        dd.text((92, 84 + 62 + 48 * i), l, font=fl, fill=(240, 240, 240))
    im.save(path)


def term_cards(script_md):
    cards = {}
    sec = script_md.split("## 7. 术语卡")[1].split("###")[0]
    for line in sec.splitlines():
        m = re.match(r"\|\s*([^|]+?)\s*\|\s*(\d+-\d+[a-z]?)[^|]*\|\s*([^|]+?)\s*\|$", line)
        if m:
            cards[m.group(2)] = (m.group(1), m.group(3).split("<br>"))
    return cards


# ---------- main ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work"); ap.add_argument("ep")
    ap.add_argument("--voice", required=True, help="folder of <unit>.wav")
    ap.add_argument("--narration", help="default studio/<ep>-narration.json")
    ap.add_argument("--script", help="default: the scripts/<work>-<ep>-*.md")
    ap.add_argument("--only-timeline", action="store_true")
    ap.add_argument("--panels", help="render only these panel clips")
    ap.add_argument("-j", type=int, default=3, help="panel clips rendered at once")
    ap.add_argument("--join", action="store_true", help="with --panels: re-render those, reuse the other clips, write the whole episode")
    ap.add_argument("--tight", action="store_true", help="shorten pauses inside and between sentences (see tighten)")
    a = ap.parse_args()
    nar = json.load(open(a.narration or os.path.join(ROOT, "studio", a.ep + "-narration.json"), encoding="utf-8"))
    script = a.script or next(os.path.join(ROOT, "scripts", f) for f in sorted(os.listdir(os.path.join(ROOT, "scripts")))
                               if f.startswith("%s-%s-" % (a.work, a.ep)) and f.endswith(".md"))
    md = open(script, encoding="utf-8").read()
    title = re.match(r"#\s*EP(\d+)\s*｜\s*(.+?)\s*·", md)
    ep_no, ep_title = int(title.group(1)), title.group(2)
    coord = re.search(r"^EP%d\s+(.+?)\s*$" % ep_no, open(os.path.join(ROOT, "works", a.work + ".md"), encoding="utf-8").read(), re.M).group(1)
    cards = term_cards(md)
    work = os.path.join(ROOT, "studio", "cut", a.ep); os.makedirs(work + "/ov", exist_ok=True); os.makedirs(work + "/clips", exist_ok=True)

    # timeline
    t, audio, subs, switches, unit_t = 0.0, [], [], [], {}
    for u in nar["units"]:
        wav = trimmed(os.path.join(a.voice, u["id"] + ".wav"))
        start_pause = t; pause = u["pause"]
        if a.tight:
            wav, pause = tighten(wav, u["text"]), tight_pause(pause)
        audio.append(np.zeros(int(pause * SR), np.float32)); t += pause
        dur = len(wav) / SR; audio.append(wav)
        unit_t[u["id"]] = (t, t + dur)
        n = len(u["text"])
        for sp in u["spans"]:
            at = t + dur * sp["at"] / n if sp["at"] else start_pause + 0.15
            if not sp["at"] and pause >= 6:      # a long written silence belongs to the panel before it
                at = t - 0.5
            if not switches or switches[-1][0] != sp["panel"]:
                switches.append((sp["panel"], at))
        if u["sub"]:
            cs = chunks(u["sub"]); tot = sum(w for _, w in cs); c0 = t
            for txt, wgt in cs:
                c1 = c0 + dur * wgt / tot
                subs.append((c0, c1, txt)); c0 = c1
        t += dur
    tail = TAIL
    last_panel = nar["panels"][-1]
    if last_panel not in {p for p, _ in switches}:       # closing panel with no narration: held in silence, then fades out
        switches.append((last_panel, t + 1.0)); tail = 1.0 + SILENT_END
    total = t + tail
    switches[0] = (switches[0][0], 0.0)
    bounds = [(p, s, switches[i + 1][1] if i + 1 < len(switches) else total) for i, (p, s) in enumerate(switches)]
    print("total %.1fs (%d:%02d), %d panels, %d subtitles" % (total, total // 60, total % 60, len(bounds), len(subs)))
    if a.only_timeline:
        for p, s, e in bounds:
            print("  %-6s %7.2f  %5.1fs" % (p, s, e - s))
        return

    # screen-text overlays, as (start, end, png) in episode time
    ov = []
    for i, (s, e, txt) in enumerate(subs):
        f = "%s/ov/sub%04d.png" % (work, i); sub_png(f, txt); ov.append((s, e, f))
    pb = {p: (s, e) for p, s, e in bounds}
    for pid, (ttl, lines) in cards.items():
        s, e = pb[pid]
        if pid == bounds[0][0]:            # the cold-open card builds up one law per spoken law (script: 随旁白逐行显现)
            starts = [unit_t[u["id"]][0] for u in nar["units"][:len(lines)]]
            for k in range(len(lines)):
                f = "%s/ov/card_%s_%d.png" % (work, pid, k); card_png(f, ttl, lines[:k + 1])
                ov.append((starts[k], starts[k + 1] if k + 1 < len(lines) else e - 0.3, f))
        else:
            f = "%s/ov/card_%s.png" % (work, pid); card_png(f, ttl, lines); ov.append((s + 0.8, min(e - 0.3, s + 10), f))
    # coordinate caption on the progress-bar panel: the panel marked in the script's 「## 2. 坐标字幕」 section
    cp = re.search(r"〔(\d+-\d+[a-z]?)〕", md.split("\n## 2.")[1].split("\n## 3.")[0]).group(1); s, e = pb[cp]; mid = (s + e) / 2
    f = work + "/ov/coord1.png"; draw_text_png(f, [coord], 76, 700); ov.append((s + 0.6, mid, f))
    f = work + "/ov/coord2.png"; draw_text_png(f, ["第%s集 · %s" % ("一二三四五六"[ep_no - 1], ep_title)], 76, 700, colors=[(240, 200, 120)])
    ov.append((mid, e - 0.2, f))

    # narration track + srt
    voice = np.concatenate(audio + [np.zeros(int(tail * SR), np.float32)])
    sf.write(work + "/narration.wav", voice, SR)
    ts = lambda x: "%02d:%02d:%02d,%03d" % (x // 3600, x % 3600 // 60, x % 60, round(x % 1 * 1000) % 1000)
    srt = "".join("%d\n%s --> %s\n%s\n\n" % (i + 1, ts(s), ts(e), txt) for i, (s, e, txt) in enumerate(subs))

    # panel clips
    want = set(a.panels.split(",")) if a.panels else None
    clips = ["%s/clips/%02d_%s.mp4" % (work, i, pid) for i, (pid, _, _) in enumerate(bounds)]

    def panel_clip(i):
        (pid, s, e), clip = bounds[i], clips[i]
        f0, f1 = round(s * FPS), round(e * FPS); nfr = f1 - f0
        if want and pid not in want:
            return
        big = "%s/clips/%s_4k.png" % (work, pid)
        im = Image.open(os.path.join(ROOT, "panels", a.work, a.ep, pid + ".png")).convert("RGB")
        w0, h0 = im.size; ch = round(w0 * 9 / 16)
        im.crop((0, (h0 - ch) // 2, w0, (h0 - ch) // 2 + ch)).resize((3840, 2160), Image.LANCZOS).save(big)
        zin = i % 2 == 0; amt = 0.16 if i == 0 else 0.08; drift = 0.3 if i % 4 < 2 else -0.3
        z = "1+%s*on/%d" % (amt, nfr) if zin else "%s-%s*on/%d" % (1 + amt, amt, nfr)
        kb = ("zoompan=z='%s':x='(iw-iw/zoom)*(0.5+%s*(on/%d-0.5))':y='(ih-ih/zoom)/2':d=1:s=%dx%d:fps=%d"
              % (z, drift, nfr, W, H, FPS))
        mine = [(max(0, os_ - s), min(e, oe) - s, of) for os_, oe, of in ov if oe > s and os_ < e]
        inputs = ["-loop", "1", "-framerate", str(FPS), "-i", big]
        for _, _, of in mine:
            inputs += ["-loop", "1", "-framerate", str(FPS), "-i", of]
        fc = "[0:v]%s[v0]" % kb
        for k, (a0, a1, _) in enumerate(mine):
            fc += ";[v%d][%d:v]overlay=0:0:enable='between(t,%.3f,%.3f)'[v%d]" % (k, k + 1, a0, a1, k + 1)
        last = "v%d" % len(mine)
        if i == 0:
            fc += ";[%s]fade=t=in:st=0:d=0.8[vf]" % last; last = "vf"
        if i == len(bounds) - 1:
            fc += ";[%s]fade=t=out:st=%.2f:d=1.5[vo]" % (last, nfr / FPS - 1.5); last = "vo"
        run(["ffmpeg", "-loglevel", "error", "-y"] + inputs + ["-filter_complex", fc, "-map", "[%s]" % last,
             "-frames:v", str(nfr), "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", clip])
        print("clip %-6s %5.1fs  %d overlays" % (pid, nfr / FPS, len(mine)), flush=True)

    with cf.ThreadPoolExecutor(a.j) as ex:
        list(ex.map(panel_clip, range(len(bounds))))
    if want and not a.join:
        return
    for (pid, s, e), c in zip(bounds, clips):      # a reused clip must still have this panel's length
        n = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", c],
                               capture_output=True, text=True, check=True).stdout.strip().strip(","))
        assert n == round(e * FPS) - round(s * FPS), "stale clip %s: %d frames" % (pid, n)

    open(work + "/clips.txt", "w").write("".join("file '%s'\n" % os.path.abspath(c) for c in clips))
    out_dir = os.path.join(ROOT, "out", a.work); os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "%s-%s.mp4" % (a.ep, datetime.date.today().strftime("%Y%m%d")))
    run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", work + "/clips.txt", "-i", work + "/narration.wav",
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000",
         "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-movflags", "+faststart", "-shortest", dest])
    open(dest[:-4] + ".srt", "w", encoding="utf-8").write(srt)
    print("wrote", os.path.relpath(dest, ROOT))


if __name__ == "__main__":
    main()
