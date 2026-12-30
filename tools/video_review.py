#!/usr/bin/env python3
"""A second pair of eyes on the finished films: the LAN DeepSeek (reads pictures, up to 50 a request; no video, no sound).

    python3 tools/video_review.py foundation ep6            # close pass (6 panels a call) + whole-episode pass
    python3 tools/video_review.py foundation ep6 --only 6-39,6-42b   # just the close calls holding these panels
    python3 tools/video_review.py foundation all --series   # one call over every panel of all episodes (contact sheets)

Frames are taken from the finished mp4 (subtitles, cards and captions included), so it judges what the viewer sees.
Answers are cached in studio/video-review/<ep>/ (delete a file to ask again). The flags are leads, not verdicts:
look at the picture and the book before changing anything. Report: studio/video-review/<ep>.json
"""
import argparse, base64, concurrent.futures as cf, glob, io, json, os, re, subprocess, sys, time, urllib.request
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); os.chdir(ROOT)
BASE = os.environ.get("FACTCHECK_BASE_URL", "http://192.168.1.51:8888/v1"); FPS = 24
FONT = ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", 26)

RULES = """这是中文解说视频《基地宇宙》：用静态漫画画格配旁白，转述阿西莫夫的机器人与基地系列。每格是一张静止画面，做缓慢推拉；旁白是配音，下方有字幕。
已经定好、不要当成问题的事：
- 丹尼尔、夫铭（04 时期）、丹莫刺尔（首相）是同一个机器人的不同身份，长相衣着不同是故意的；前几集不说破。骡在被揭穿之前以小丑身份出场。同一人物年轻、年老造型不同。
- 群像、象征画面（光线、刻度轴、星图）是示意，不要求和旁白逐字对应。画风在漫画边框和满幅之间切换是允许的。
- 一格只画一个瞬间：旁白里先后说了几件事，画面画出其中一件就够了；没画出来的人和动作不算问题，画面和旁白直接冲突才算。
- 远星号的控制台上有两个发光的手印（感应板），是道具。
- 片尾、冷开场的停顿和静音是故意的。
观众（项目主人）在意的事：
- 画面必须和旁白说的一致：人物是谁、几个人、男女老少、在做什么、道具、场所、白天黑夜。
- 同一场戏连续几格：人数、座位、衣服、道具、背景要接得上；人物要和定型图是同一个人、同一身衣服。
- 太空、银河时代的城市和飞船必须像遥远的未来：不能有电线杆、烟囱、砖房、老式汽车、街灯、海船、螺旋桨飞机。（地球近未来的《我，机器人》故事除外。）
- 画错的手（六指、断手）、多出来的肢体、重复的同一个人、乱码文字、残留的水印、字幕错字或遮住要紧的东西。"""

CLOSE = RULES + """

下面按时间顺序给你一段成片的画格。每格先给编号、时间、旁白，再给 1–2 张成片截图；最前面是相关人物的定型图。
先逐格真正看图，再报问题。只报你在图上确实看得见、说得出位置的问题；拿不准的把 sure 写成 low。没有问题的格不要写进 issues。不要因为"可以更好"而报。

只输出一个 JSON 对象，不要别的文字：
{"seen":{"格号":"一句话：图上实际有什么（人数、衣服、动作、地点）", …每格都要写},
 "issues":[{"panel":"格号","kind":"画面与旁白不符|人物不像定型图|前后不连贯|时代感不对|画错|字幕或文字|其他","severity":"high|mid|low","sure":"high|low","what":"图上哪里、是什么样","why":"旁白或前后格是什么，为什么算问题"}]}"""

WHOLE = RULES + """

下面是%s的全部画格，按播放顺序拼成缩略图（每格左上角是格号），旁白全文在最后。请像第一次看片的观众那样从头看到尾。重点：
1. 讲不清的地方：哪一段观众会跟不上、哪个人物没介绍就出现、哪条剧情线没有交代结局、前后说法互相矛盾。
2. 画面在大段上的问题：同一人物或场所在不同格里变了样、相邻画面太像或跳得太突然、一张图停得太久（时长已给出）。
3. 开头和结尾有没有力，哪里拖、哪里突兀。
只报具体的、指得出格号的问题，最多 15 条，按重要性排。小图看不清的细节不要猜。

只输出一个 JSON 对象：
{"verdict":"三到五句话的总评","issues":[{"panel":"格号或范围","kind":"…","severity":"high|mid|low","sure":"high|low","what":"…","why":"…","fix":"建议怎么改"}]}"""


def film(work, ep):
    return sorted(f for f in glob.glob("out/%s/%s-2*.mp4" % (work, ep)))[-1]


def timeline(work, ep):
    """[(panel, start, end)] from the clips the film was joined from"""
    clips = sorted(glob.glob("studio/cut/%s/clips/*.mp4" % ep), key=lambda f: int(os.path.basename(f).split("_")[0]))
    def frames(c):
        return int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", c],
                                  capture_output=True, text=True, check=True).stdout.strip().strip(","))
    def rate(c):
        n, d = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", c],
                              capture_output=True, text=True, check=True).stdout.strip().strip(",").split("/")
        return int(n) / int(d)
    with cf.ThreadPoolExecutor(8) as ex:
        n = list(ex.map(frames, clips))
    fps, t, out = rate(clips[0]), 0, []
    for c, k in zip(clips, n):
        out.append((os.path.basename(c)[:-4].split("_")[1], t / fps, (t + k) / fps)); t += k
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", film(work, ep)],
                               capture_output=True, text=True, check=True).stdout)
    assert abs(dur - t / fps) < 0.5, "clips and film differ: %s %.1f %.1f" % (ep, t / fps, dur)
    return out


def grab(work, ep, tl):
    """one frame from the middle of a panel, two from a panel of 12 s or more"""
    d = "studio/video-review/%s/frames" % ep; os.makedirs(d, exist_ok=True); f = film(work, ep); jobs = {}
    for pid, s, e in tl:
        ts = [s + (e - s) * .5] if e - s < 12 else [s + (e - s) * .25, s + (e - s) * .75]
        jobs[pid] = [("%s/%s-%d-%d.jpg" % (d, pid, k, round(t * 10)), t) for k, t in enumerate(ts)]
    def one(j):
        if not os.path.exists(j[0]) or os.path.getmtime(j[0]) < os.path.getmtime(f):
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "%.2f" % j[1], "-i", f, "-frames:v", "1", "-vf", "scale=1120:-1", "-q:v", "3", j[0]], check=True)
    with cf.ThreadPoolExecutor(6) as ex:
        list(ex.map(one, [j for v in jobs.values() for j in v]))
    return {p: [j[0] for j in v] for p, v in jobs.items()}


def pic(im):
    if isinstance(im, str):
        data = open(im, "rb").read()
    else:
        b = io.BytesIO(); im.convert("RGB").save(b, "JPEG", quality=88); data = b.getvalue()
    return {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(data).decode()}}


def ask(content, cache, effort, budget):
    if os.path.exists(cache):
        return json.load(open(cache, encoding="utf-8"))
    body = {"model": "default", "messages": [{"role": "user", "content": content}], "temperature": 0,
            "reasoning_effort": effort, "thinking_budget": budget, "max_tokens": budget + 16000}
    t = time.time(); err = None
    for k in range(3):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(BASE + "/chat/completions", json.dumps(body).encode(),
                                                                        {"Content-Type": "application/json"}), timeout=1500))
            txt = r["choices"][0]["message"]["content"] or ""
            res = json.loads(re.search(r"\{.*\}", txt, re.S).group(0))
            res["_usage"] = r.get("usage"); res["_seconds"] = round(time.time() - t)
            json.dump(res, open(cache, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print("%s  %ds  %d issues" % (os.path.basename(cache), res["_seconds"], len(res.get("issues", []))), flush=True)
            return res
        except urllib.error.HTTPError as e:
            err = "%s %s" % (e, e.read()[:300])
        except (OSError, ValueError, AttributeError, KeyError) as e:
            err = repr(e)
        body["temperature"] = 0.3; time.sleep(5)
    print("FAILED", cache, err, flush=True)
    return {"issues": [], "_failed": err}


def narration(ep):
    """panel -> what is said over it (a sentence running over two panels is listed under both)"""
    out = {}
    for u in json.load(open("studio/%s-narration.json" % ep, encoding="utf-8"))["units"]:
        sp = u["spans"]
        for i, s in enumerate(sp):
            out[s["panel"]] = out.get(s["panel"], "") + u["text"][s["at"]:sp[i + 1]["at"] if i + 1 < len(sp) else None]
    return out


class Cast:
    def __init__(self, work, ep):
        self.zh = {c["id"]: c["zh"] for c in json.load(open("assets/%s-cast.json" % work, encoding="utf-8"))["characters"]}
        self.panels = {p["id"]: p for p in json.load(open("panels/%s/%s.json" % (work, ep), encoding="utf-8"))["panels"]}
        self.form = {}
        for p in self.panels.values():
            for r in self.raw(p):
                self.form.setdefault(r[0], r)

    def raw(self, p):
        out = []
        for r in list(p.get("refs") or []) + list(p.get("imgs") or []):
            x = r.split(":")
            if x[0] != "comp":
                out.append((x[0], x[1] if len(x) > 1 and x[1] else "main"))
        return out

    def of(self, pids, nar):
        want = []
        for pid in pids:
            want += self.raw(self.panels.get(pid, {}))
            for cid, r in self.form.items():
                if self.zh.get(cid, "\0").split("·")[-1] in nar.get(pid, ""):
                    want.append(r)
        res = []
        for cid, form in dict.fromkeys(want):
            f = "assets/cast/%s/%s_full.png" % (cid, form)
            if os.path.exists(f) and len(res) < 9:
                im = Image.open(f).convert("RGB"); im.thumbnail((640, 640)); res.append((self.zh.get(cid, cid), form, im))
        return res


def mmss(t):
    return "%d:%02d" % (t // 60, t % 60)


def close_calls(work, ep, a, tl, fr, nar):
    cast = Cast(work, ep); step = 5; calls = []
    for i in range(0, max(1, len(tl) - 1), step):
        part = tl[i:i + step + 1]; ids = [p for p, _, _ in part]
        if a.only and not set(ids) & set(a.only.split(",")):
            continue
        c = [{"type": "text", "text": CLOSE + "\n\n【定型图】"}]
        for zh, form, im in cast.of(ids, nar):
            c += [{"type": "text", "text": "%s（%s）" % (zh, form)}, pic(im)]
        c.append({"type": "text", "text": "【成片画格】"})
        for p, s, e in part:
            c.append({"type": "text", "text": "〔%s〕%s–%s 旁白：%s" % (p, mmss(s), mmss(e), nar.get(p, "（无旁白）"))}); c += [pic(f) for f in fr[p]]
        calls.append((c, "studio/video-review/%s/close-%s.json" % (ep, ids[0])))
    return calls


def sheets(tl, fr, cols=3, rows=3, w=620):
    h = round(w * 9 / 16); out = []
    for i in range(0, len(tl), cols * rows):
        im = Image.new("RGB", (cols * w, rows * h), "white"); d = ImageDraw.Draw(im)
        for k, (p, _, _) in enumerate(tl[i:i + cols * rows]):
            x, y = k % cols * w, k // cols * h
            im.paste(Image.open(fr[p][0]).convert("RGB").resize((w - 4, h - 4)), (x, y))
            d.rectangle((x, y, x + 92, y + 34), fill="black"); d.text((x + 6, y + 3), p, fill="yellow", font=FONT)
        out.append(im)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("work"); ap.add_argument("ep")
    ap.add_argument("--only"); ap.add_argument("--series", action="store_true"); ap.add_argument("-j", type=int, default=3)
    a = ap.parse_args()
    eps = ["ep%d" % i for i in range(1, 7)] if a.ep == "all" else a.ep.split(",")
    calls, whole = {}, {}
    for ep in eps:
        tl = timeline(a.work, ep); fr = grab(a.work, ep, tl); nar = narration(ep)
        said = "\n".join("〔%s〕%s（%.0f秒）%s" % (p, mmss(s), e - s, nar.get(p, "（无旁白）")) for p, s, e in tl)
        whole[ep] = (sheets(tl, fr), said)
        if a.series:
            continue
        calls[ep] = [(c, f, "low", 8000) for c, f in close_calls(a.work, ep, a, tl, fr, nar)]
        if not a.only:
            calls[ep].append(([{"type": "text", "text": WHOLE % ("第%s集" % ep[2:])}] + [pic(s) for s in whole[ep][0]]
                              + [{"type": "text", "text": "【旁白全文】\n" + said}], "studio/video-review/%s/whole.json" % ep, "medium", 24000))
        print(ep, len(tl), "panels,", sum(map(len, fr.values())), "frames,", len(calls[ep]), "calls", flush=True)
    if a.series:
        c = [{"type": "text", "text": WHOLE % "全系列六集" + "\n这一遍只看跨集的问题：同一人物、场所、飞船、道具在不同集里是否一致；前面埋的线后面有没有收；固定句和刻度轴是否一致；六集之间说法有没有矛盾。"}]
        for ep in eps:
            c += [{"type": "text", "text": "【%s】" % ep}] + [pic(s) for s in whole[ep][0]]
        c.append({"type": "text", "text": "【旁白全文】\n" + "\n\n".join("== %s\n%s" % (ep, whole[ep][1]) for ep in eps)})
        print("series:", sum(len(whole[e][0]) for e in eps), "sheets", flush=True)
        return ask(c, "studio/video-review/series.json", "medium", 40000)
    with cf.ThreadPoolExecutor(a.j) as ex:
        fut = {ep: [(f, ex.submit(ask, c, f, eff, b)) for c, f, eff, b in cs] for ep, cs in calls.items()}
        for ep, fs in fut.items():
            rep = {"film": film(a.work, ep), "issues": [], "seen": {}, "failed": []}
            for f, fu in fs:
                r = fu.result(); kind = "whole" if f.endswith("whole.json") else "close"
                rep["issues"] += [dict(i, **{"pass": kind}) for i in r.get("issues", [])]; rep["seen"].update(r.get("seen", {}))
                if "verdict" in r: rep["verdict"] = r["verdict"]
                if "_failed" in r: rep["failed"].append(f)
            if not a.only:
                json.dump(rep, open("studio/video-review/%s.json" % ep, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print("==", ep, len(rep["issues"]), "issues; panels described", len(rep["seen"]), "; failed", rep["failed"], flush=True)


if __name__ == "__main__":
    main()
