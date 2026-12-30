#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compare each look's drawing prompt with what the novels say (assets/<work>-cast-quotes.json).

    python3 -I tools/cast_audit.py assets/foundation-cast.json            # -> studio/<work>-cast-audit.md

The LLM only lists candidate contradictions, each tied to a quote; a person checks them before any redraw.
"""
import argparse, concurrent.futures as cf, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast_quotes import ask, parse   # same LLM call and cache

PROMPT = """角色：{zh}（{en}）{label}
我们给画图模型的英文外观描述：
{prompt}

小说原文里对这个角色外观的描写（编号）：
{quotes}

请只找出「外观描述」与「原文」明确矛盾的地方（颜色、发型、年龄、体型、衣着样式、机器人构造等），以及原文明确写了、外观描述却漏掉的醒目特征。
不要提原文没写的东西，不要提风格、姿势。没有就输出 []。
只输出 JSON 数组：[{{"issue": "一句话说明", "quote_ids": [编号], "fix": "建议改成的英文短语"}}]"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cast")
    ap.add_argument("--only")
    ap.add_argument("--llm", default="claude")
    ap.add_argument("-j", type=int, default=6)
    a = ap.parse_args()
    cast = json.load(open(a.cast, encoding="utf-8"))
    quotes = json.load(open(a.cast.replace("-cast.json", "-cast-quotes.json"), encoding="utf-8"))
    want = set(a.only.split(",")) if a.only else None
    jobs = []
    for ch in cast["characters"]:
        for fm in ch["forms"]:
            key = "%s:%s" % (ch["id"], fm["form"])
            qs = [q for q in quotes.get(key, []) if q.get("kind") != "声音"]
            if (want and ch["id"] not in want and key not in want) or not qs:
                continue
            p = PROMPT.format(zh=ch["zh"], en=ch["en"], label=("· " + fm["label"]) if fm.get("label") else "",
                              prompt=fm["appearance"], quotes="\n".join("[%d] %s" % (i, q["quote"]) for i, q in enumerate(qs)))
            jobs.append((key, qs, p))
    out = {}
    with cf.ThreadPoolExecutor(a.j) as ex:
        futs = {ex.submit(ask, p, a.llm): (key, qs) for key, qs, p in jobs}
        for fu in cf.as_completed(futs):
            key, qs = futs[fu]
            try:
                out[key] = (qs, parse(fu.result()))
            except Exception as e:
                print("FAIL", key, e, file=sys.stderr)
    work = os.path.basename(a.cast).replace("-cast.json", "")
    md = ["# 角色外观核对（%s）" % work, "",
          "由 tools/cast_audit.py 生成：LLM 对照原文摘录列出的**候选**矛盾，须人工确认后再改 assets/%s-cast.json。" % work, ""]
    for ch in cast["characters"]:
        for fm in ch["forms"]:
            key = "%s:%s" % (ch["id"], fm["form"])
            if key not in out or not out[key][1]:
                continue
            qs, issues = out[key]
            md.append("## %s %s%s" % (key, ch["zh"], (" · " + fm["label"]) if fm.get("label") else ""))
            for it in issues:
                refs = []
                for i in it.get("quote_ids", []):
                    try:
                        q = qs[int(i)]
                        refs.append("「%s」（%s %s L%d）" % (q["quote"], q["book"], q["chapter"], q["line"]))
                    except (ValueError, IndexError, TypeError):
                        pass
                md.append("- %s　→ `%s`" % (it.get("issue", ""), it.get("fix", "")))
                for r in refs:
                    md.append("  - %s" % r)
            md.append("")
    path = os.path.join(os.path.dirname(os.path.abspath(a.cast)), "..", "studio", "%s-cast-audit.md" % work)
    open(path, "w", encoding="utf-8").write("\n".join(md))
    print("%d looks checked, %d with issues -> %s" % (len(out), sum(1 for v in out.values() if v[1]), os.path.normpath(path)))


if __name__ == "__main__":
    main()
