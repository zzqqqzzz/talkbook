#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check drawn panels against their acceptance checklist (panels/<work>/<ep>.json -> panels[].checks).

A vision model answers every checklist item and counts the figures and their limbs; this script,
not the model, decides: any failed `must`, any `must_not` present, or a wrong head count -> fail.

    python3 -I tools/check_panels.py foundation ep1 panels/foundation/ep1/1-12.png ...
    python3 -I tools/check_panels.py foundation ep1 --calibrate studio/panel-calibration.json --llm claude:haiku
    python3 -I tools/check_panels.py foundation ep1 --calibrate studio/panel-calibration.json --llm http://192.168.1.69:8080

--llm: claude:<model> (claude -p, the image read with its Read tool) or an OpenAI-compatible base URL
(the llama-server on the AI VM; it shares the GPU with ComfyUI, so draw first, then switch and check).
"""
import argparse, base64, concurrent.futures as cf, hashlib, json, os, re, shutil, subprocess, sys, tempfile, urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CACHE = os.path.join(ROOT, "studio", ".check-cache")

PROMPT = """你是漫画分镜的验收员。请仔细看这张画格，逐项核对下面的清单。要严格：清单要求画面做到的事，看不出来就判不满足。
清单里的人名只是标签：按描述的外貌（发色、衣着、体型等）判断是不是这个角色，不要因为画面无法证明名字或确切年龄而判不满足。

这一格要配的旁白：{narration}

第一步，只列出画面里的主要角色（人物和机器人），对每一个数清楚看得见的头、手臂、腿。人群（一群挤在一起的小人，无论在背景还是画面中央）不列，也不算 problem；humans 计数也不含人群，人群只按清单条目判断。
problem 只写你确实看到的错误：多出的头/手臂/腿/手指、两个身体共用肢体、同一角色重复出现。
被画框裁掉、被遮挡、太小看不清的部分不是错误，写在 unclear 里。

第二步，逐项判断清单：
{items}

只输出 JSON，不要别的文字：
{{"figures": [{{"what": "人类|机器人", "desc": "一句话描述", "heads": 1, "arms": 2, "legs": 2, "problem": "确实看到的错误，没有就写空字符串", "unclear": "看不清的部分"}}],
  "humans": 人类数量, "robots": 机器人数量,
  "items": [{{"id": "清单编号", "ok": true 或 false, "why": "依据画面的一句话"}}]}}
注意 ok 的含义：must/should 项 ok=true 表示画面满足它；must_not 项 ok=true 表示画面里没有出现这种问题。"""


def checklist(checks):
    items = []
    for kind, tag in (("must", "M"), ("should", "S"), ("must_not", "N")):
        for i, t in enumerate(checks.get(kind, []), 1):
            items.append(("%s%d" % (tag, i), kind, t))
    return items


def small(path, d):
    out = os.path.join(d, "panel.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-vf", "scale=1024:-2", out], check=True)
    return out


def ask(prompt, image, llm):
    key = hashlib.sha1((llm + prompt).encode() + open(image, "rb").read()).hexdigest()
    cp = os.path.join(CACHE, key + ".txt")
    if os.path.exists(cp):
        return open(cp, encoding="utf-8").read()
    with tempfile.TemporaryDirectory() as d:
        img = small(image, d)
        if llm.startswith("claude"):
            model = llm.partition(":")[2] or "haiku"
            r = subprocess.run(["claude", "-p", "--model", model, "--output-format", "text", "--allowedTools", "Read",
                                "--system-prompt", "你是严谨的漫画分镜验收员，只输出 JSON。"],
                               input="先用 Read 工具查看图片文件 %s ，然后：\n\n%s" % (img, prompt),
                               capture_output=True, text=True, cwd=d, timeout=900)
            if r.returncode:
                raise RuntimeError(r.stderr[-400:] or r.stdout[-400:])
            out = r.stdout
        else:
            b64 = base64.b64encode(open(img, "rb").read()).decode()
            body = json.dumps({"temperature": 0, "max_tokens": 4000, "messages": [{"role": "user", "content": [
                {"type": "image_url", "image_url": {"url": "data:image/png;base64," + b64}},
                {"type": "text", "text": prompt + "\n/no_think"}]}]}).encode()
            req = urllib.request.Request(llm.rstrip("/") + "/v1/chat/completions", body, {"Content-Type": "application/json"})
            out = json.load(urllib.request.urlopen(req, timeout=900))["choices"][0]["message"]["content"]
    os.makedirs(CACHE, exist_ok=True)
    open(cp, "w", encoding="utf-8").write(out)
    return out


def judge(panel, image, llm):
    checks = panel["checks"]
    items = checklist(checks)
    prompt = PROMPT.format(narration=checks.get("narration", ""),
                           items="\n".join("[%s] (%s) %s" % (i, k, t) for i, k, t in items))
    raw = ask(prompt, image, llm)
    m = re.search(r"\{.*\}", raw, re.S)
    try:
        ans = json.loads(m.group(0))
    except (AttributeError, json.JSONDecodeError):
        return {"verdict": "error", "reasons": ["回答不是 JSON"], "raw": raw[-300:]}
    got = {str(x.get("id")): x for x in ans.get("items", [])}
    reasons = []
    for i, kind, t in items:
        x = got.get(i)
        if kind == "should":
            continue
        if x is None or x.get("ok") is not True:
            reasons.append("%s %s%s" % (i, t[:30], ("：" + x.get("why", "")) if x else "：未作答"))
    want = checks.get("count", {})
    for k in ("humans", "robots"):
        if isinstance(want.get(k), int) and ans.get(k) != want[k]:
            reasons.append("数量：%s 应为 %d，模型数出 %s" % (k, want[k], ans.get(k)))
    for f in ans.get("figures", []):
        if f.get("problem") or f.get("heads", 1) != 1:
            reasons.append("人物异常：%s %s" % (f.get("desc", ""), f.get("problem", "")))
    soft = [i for i, kind, _ in items if kind == "should" and got.get(i, {}).get("ok") is not True]
    return {"verdict": "fail" if reasons else "pass", "reasons": reasons, "should_missed": soft, "answer": ans}


def panel_of(spec, path):
    pid = re.match(r"(\d+-\d+[a-z]?)", os.path.basename(path)).group(1)
    return next(p for p in spec["panels"] if p["id"] == pid)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work")
    ap.add_argument("ep")
    ap.add_argument("images", nargs="*")
    ap.add_argument("--calibrate", help="labels file: run every labelled image and compare")
    ap.add_argument("--llm", default="claude:haiku")
    ap.add_argument("-j", type=int, default=4)
    a = ap.parse_args()
    spec = json.load(open(os.path.join(ROOT, "panels", a.work, a.ep + ".json"), encoding="utf-8"))
    labels = {}
    if a.calibrate:
        labels = json.load(open(a.calibrate, encoding="utf-8"))["labels"]
        roots = [os.path.join(ROOT, "studio", "panel-candidates", a.work), os.path.join(ROOT, "panels", a.work)]
        a.images = [next(os.path.join(r, k) for r in roots if os.path.exists(os.path.join(r, k))) for k in labels]
    res = {}
    with cf.ThreadPoolExecutor(a.j) as ex:
        futs = {ex.submit(judge, panel_of(spec, im), im, a.llm): im for im in a.images}
        for fu in cf.as_completed(futs):
            im = futs[fu]
            try:
                res[im] = fu.result()
            except Exception as e:
                res[im] = {"verdict": "error", "reasons": [str(e)[:200]]}
    rows, agree = [], 0
    for im in a.images:
        r = res[im]
        name = os.path.relpath(im, ROOT)
        key = next((k for k in labels if im.endswith(k)), None)
        truth = labels[key][0] if key else None
        ok = truth == r["verdict"]
        agree += ok
        mark = "" if truth is None else ("✓" if ok else "✗ 人工判 %s：%s" % (truth, labels[key][1]))
        print("%-4s %-52s %s" % (r["verdict"], name, mark))
        for why in r["reasons"][:6]:
            print("       - " + why)
        rows.append(dict(r, image=name, truth=truth))
    tag = re.sub(r"\W+", "_", a.llm)[-30:]
    out = os.path.join(ROOT, "studio", "check-%s-%s.json" % (a.ep, tag))
    json.dump(rows, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if labels:
        tp = sum(1 for r in rows if r["truth"] == "fail" and r["verdict"] == "fail")
        fn = sum(1 for r in rows if r["truth"] == "fail" and r["verdict"] == "pass")
        fp = sum(1 for r in rows if r["truth"] == "pass" and r["verdict"] == "fail")
        print("\n%s: %d/%d 与人工一致；坏图抓到 %d、漏放 %d；好图误杀 %d -> %s" % (a.llm, agree, len(rows), tp, fn, fp, os.path.relpath(out, ROOT)))


if __name__ == "__main__":
    main()
