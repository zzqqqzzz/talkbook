#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fact-check script panels against one whole book with the LAN DeepSeek (OpenAI-compatible, 1M context).

The book goes in whole, every line prefixed with its line number, so verdicts cite the same L-numbers as
research/canon-facts.md and tools/cite.py. Nothing leaves the LAN.

    python3 -I tools/factcheck.py scripts/foundation-ep2-zeroth-law.md 10 --panels 2-03,2-08:2-18
    python3 -I tools/factcheck.py scripts/foundation-ep2-zeroth-law.md 12 --panels 2-01:2-02,2-37:2-54 --out scripts/reviews/x.md

Output: a markdown report (default scripts/reviews/<script>-factcheck-<book>.md) plus the raw JSON next to it.
Verdicts are leads, not rulings: re-check every non-"supported" item with tools/cite.py before changing the script.
"""
import argparse, glob, json, os, re, sys, time, urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BASE = os.environ.get("FACTCHECK_BASE_URL", "http://192.168.1.51:8888/v1")

ap = argparse.ArgumentParser()
ap.add_argument("script")
ap.add_argument("book", help="book number, the file prefix in research/book-text/ (e.g. 10)")
ap.add_argument("--panels", required=True, help="comma list of ids or ranges, e.g. 2-03,2-08:2-18")
ap.add_argument("--effort", default="high")
ap.add_argument("--budget", type=int, default=48000,
                help="most reasoning tokens before the server makes the model answer (server field thinking_budget)")
ap.add_argument("--out")
ap.add_argument("--timeout", type=int, default=3600)
ap.add_argument("--dry", action="store_true", help="print the selected panels and exit")
a = ap.parse_args()

# --- book, numbered
path = glob.glob(os.path.join(ROOT, "research", "book-text", a.book + "-*.txt"))[0]
title = re.sub(r"^\d+-银河帝国\d*：", "", os.path.basename(path))[:-4]
book = "".join("L%d\t%s" % (i, l) for i, l in enumerate(open(path, encoding="utf-8"), 1))

# --- panels: narration paragraphs keyed by the 〔id〕 they start with; un-marked paragraphs join the previous panel
def key(pid):
    m = re.match(r"(\d+)-(\d+)([a-z]?)$", pid)
    return (int(m.group(1)), int(m.group(2)), m.group(3))

wanted = []
for part in a.panels.split(","):
    lo, _, hi = part.partition(":")
    wanted.append((key(lo), key(hi or lo)))

text = open(a.script, encoding="utf-8").read()
body = text.split("\n## 7.")[0]
panels, cur = {}, None
for line in body.splitlines():
    s = line.strip()
    if not s or s.startswith(("#", ">", "|", "---")) or re.fullmatch(r"（[^）]*）", s):
        continue
    for pid, seg in re.findall(r"〔([\d]+-[\d]+[a-z]?)〕([^〔]*)", s) or [(None, s)]:
        if pid:
            cur = pid
        if cur:
            panels[cur] = (panels.get(cur, "") + seg.replace("*", "").strip())
sel = [(p, t) for p, t in panels.items() if any(lo <= key(p) <= hi for lo, hi in wanted)]
if not sel:
    sys.exit("no panels matched " + a.panels)
claims = "\n".join("〔%s〕%s" % (p, t) for p, t in sel)
if a.dry:
    sys.exit(print(claims))

prompt = f"""你是一名严格的事实核查员。下面是阿西莫夫《{title}》读客版（叶李华等译）的全文，每行前面是行号（L数字）。
之后是一部解说视频的旁白稿片段，每段前面是画格编号。旁白是用自己的话转述，不要求逐字一致。

任务：把每段旁白拆成独立的事实陈述（人物、数字、时间、因果、谁做了什么、谁说了什么、先后顺序），逐条对照本书核查。
- 只核查与本书情节有关的陈述；明显属于别的书、或属于旁白自己的评论和比喻的，标 out_of_scope。
- verdict 只能是：supported（书中有依据）、contradicted（与书中内容冲突）、unsupported（书中找不到依据，可能是编的或夸大）、out_of_scope。
- supported / contradicted 必须给出行号和一小段原文（不超过 60 字）作为证据；unsupported 说明你找过哪些地方。
- 特别注意：主语是否弄错（是谁做的）、先后顺序、数字、"第一次""唯一""只有"这类绝对化说法、把推测说成事实。
- 不要放过小错，也不要把合理的转述判成错。

只输出一个 JSON 数组，不要任何别的文字。每个元素：
{{"panel":"2-xx","claim":"…","verdict":"…","lines":"L123–125","quote":"…","note":"…"}}

===== 全书开始 =====
{book}
===== 全书结束 =====

===== 旁白稿片段 =====
{claims}
"""

req = {
    "model": "default",
    "messages": [{"role": "user", "content": prompt}],
    "reasoning_effort": a.effort,
    "temperature": 0,
    "thinking_budget": a.budget,
    "max_tokens": a.budget + 32000,
}
t0 = time.time()
print("book %s (%s), %d chars; %d panels; sending…" % (a.book, title, len(book), len(sel)), flush=True)
r = urllib.request.Request(BASE + "/chat/completions", data=json.dumps(req).encode(),
                           headers={"Content-Type": "application/json"})
resp = json.load(urllib.request.urlopen(r, timeout=a.timeout))
out = resp["choices"][0]["message"]["content"] or ""
print("done in %.0fs; usage %s" % (time.time() - t0, resp.get("usage")), flush=True)
used = ((resp.get("usage") or {}).get("completion_tokens_details") or {}).get("reasoning_tokens") or 0
if used >= a.budget:
    print("note: reasoning was cut at --budget %d; check this answer more closely" % a.budget, flush=True)
if not out.strip():
    sys.exit("no answer (finish_reason=%s): the answer did not fit. "
             "Split --panels into 3-6 panels and/or lower --budget." % resp["choices"][0].get("finish_reason"))

m = re.search(r"\[.*\]", out, re.S)
try:
    items = json.loads(m.group(0)) if m else []
except json.JSONDecodeError:
    items = []

stem = os.path.splitext(os.path.basename(a.script))[0]
md = a.out or os.path.join(ROOT, "scripts", "reviews", "%s-factcheck-%s.md" % (stem, a.book))
if not md.endswith(".md"):   # "--out …-10v14" once lost its last 3 chars and overwrote …-10.json
    md += ".md"
os.makedirs(os.path.dirname(md), exist_ok=True)
open(md[:-3] + ".json", "w", encoding="utf-8").write(out)
order = {"contradicted": 0, "unsupported": 1, "supported": 2, "out_of_scope": 3}
items.sort(key=lambda x: (order.get(x.get("verdict"), 9), key(x.get("panel", "0-0")) if re.match(r"\d+-\d+", x.get("panel", "")) else (0, 0, "")))
with open(md, "w", encoding="utf-8") as f:
    f.write("# 事实核查 · %s × 《%s》\n\n> 机审（LAN DeepSeek，reasoning=%s，%s）。结论只是线索：非 supported 的条目须用 tools/cite.py 回读底本后再改稿。\n\n"
            % (stem, title, a.effort, time.strftime("%Y-%m-%d")))
    counts = {}
    for x in items:
        counts[x.get("verdict")] = counts.get(x.get("verdict"), 0) + 1
    f.write("统计：%s\n\n" % "，".join("%s %d" % kv for kv in sorted(counts.items(), key=lambda kv: order.get(kv[0], 9))))
    if not items:
        f.write("（未能解析出 JSON，原始输出见同名 .json）\n")
    f.write("| 格 | 判定 | 陈述 | 行号 | 原文 | 说明 |\n|---|---|---|---|---|---|\n")
    for x in items:
        cell = lambda k: str(x.get(k, "")).replace("|", "／").replace("\n", " ")
        f.write("| %s | %s | %s | %s | %s | %s |\n" % tuple(cell(k) for k in ("panel", "verdict", "claim", "lines", "quote", "note")))
print(md)
print("counts:", counts if items else "unparsed")
