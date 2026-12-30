#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chapter-by-chapter plot outline of one whole book from the LAN DeepSeek, every event tagged with its line number.

For planning an episode skeleton: it says where things happen, so the facts can then be checked with tools/cite.py.
The book goes in whole, every line prefixed with L<n> (same numbering as cite.py / canon-facts.md). Nothing leaves the LAN.

    python3 -I tools/outline.py 04 --out research/outlines/04.md
    python3 -I tools/outline.py 05 --focus "铎丝之死的经过；谢顿晚年和死" --out research/outlines/05.md

The outline is a lead, not a source: canon-facts.md cites the book lines themselves, never this file.
research/outlines/ holds book content, so like research/book-text/ it is local only and never published.
"""
import argparse, glob, json, os, re, sys, time, urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BASE = os.environ.get("FACTCHECK_BASE_URL", "http://192.168.1.51:8888/v1")

ap = argparse.ArgumentParser()
ap.add_argument("book", help="book number, the file prefix in research/book-text/ (e.g. 04)")
ap.add_argument("--focus", default="", help="extra questions to answer in detail, with line numbers")
ap.add_argument("--events", type=int, default=60, help="about how many events in the whole outline")
ap.add_argument("--effort", default="medium")
ap.add_argument("--budget", type=int, default=32000,
                help="most reasoning tokens before the server makes the model answer (server field thinking_budget)")
ap.add_argument("--out", required=True)
ap.add_argument("--timeout", type=int, default=3600)
a = ap.parse_args()
if not a.out.endswith(".md"):
    a.out += ".md"

path = glob.glob(os.path.join(ROOT, "research", "book-text", a.book + "-*.txt"))[0]
title = re.sub(r"^\d+-银河帝国\d*：", "", os.path.basename(path))[:-4]
book = "".join("L%d\t%s" % (i, l) for i, l in enumerate(open(path, encoding="utf-8"), 1))

prompt = f"""下面是小说《{title}》的全文，每行开头是行号（L123）。

请写一份按章节的情节大纲，供视频编剧查找出处：
- 按章（或篇）分节，每节用「### 章名（起始行号）」开头。
- 每节列出这一章里推动情节的关键事件，每条一行：「- L行号：事件（谁、做了什么、结果）」。行号写事件实际发生或被说出的那一行，不要写章首。
- 全书共约 {a.events} 条。人物第一次出场时注明身份。
- 只写书里写了的东西；不要补充你对这部作品的记忆或评论，不要写改编作品的情节。
- 关键对白可以短引原文（不超过 30 字）并注行号。
- 最后一节「## 结局」：用 5–10 条说清楚全书主要悬念各自怎样收场，每条带行号。
{"- 另外单列一节「## 重点问题」，逐条详细回答（每条带行号，书里没有的写「书中未写」）：" + a.focus if a.focus else ""}

===== 全文 =====
{book}
"""
req = {"model": "default", "messages": [{"role": "user", "content": prompt}],
       "reasoning_effort": a.effort, "temperature": 0,
       "thinking_budget": a.budget, "max_tokens": a.budget + 32000}
t0 = time.time()
print("book %s (%s), %d chars; sending…" % (a.book, title, len(book)), flush=True)
r = urllib.request.Request(BASE + "/chat/completions", data=json.dumps(req).encode(), headers={"Content-Type": "application/json"})
resp = json.load(urllib.request.urlopen(r, timeout=a.timeout))
out = resp["choices"][0]["message"]["content"] or ""
print("done in %.0fs; usage %s" % (time.time() - t0, resp.get("usage")), flush=True)
used = ((resp.get("usage") or {}).get("completion_tokens_details") or {}).get("reasoning_tokens") or 0
if used >= a.budget:
    print("note: reasoning was cut at --budget %d; check this answer more closely" % a.budget, flush=True)
if not out.strip():
    sys.exit("no answer (finish_reason=%s); try a smaller --budget" % resp["choices"][0].get("finish_reason"))
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
open(a.out, "w", encoding="utf-8").write("# 《%s》情节大纲（DeepSeek，%s；线索，不是出处）\n\n%s\n" % (
    title, time.strftime("%Y-%m-%d"), out))
print("wrote", a.out)
