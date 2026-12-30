#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Find what the novels actually say a character looks like and wears.

For every look (character:form) in assets/<work>-cast.json:
  1. grep the look's books (forms[].books, research/book-text prefixes) for its names (forms[].names);
     a hit's paragraph plus the next two are one candidate window;
  2. keep windows that use appearance / clothing words, plus the first three mentions in each book
     (introductions are where looks get described), best 40 by keyword count;
  3. ask an LLM which sentences describe *this* person's looks, clothes or voice;
  4. keep only quotes found verbatim in the window, so nothing invented gets through.

    python3 -I tools/cast_quotes.py assets/foundation-cast.json              # all looks, cached
    python3 -I tools/cast_quotes.py assets/foundation-cast.json --only fallom,robbie --force

Writes assets/<work>-cast-quotes.json: {"id:form": [{"book","chapter","line","kind","quote"}]}.
The LLM is `claude -p --model haiku` (no API key needed); --llm URL uses an OpenAI-compatible
server instead, e.g. the llama-server on the AI VM.
"""
import argparse, concurrent.futures as cf, glob, hashlib, json, os, re, subprocess, sys, tempfile, urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BOOKS = os.path.join(ROOT, "research", "book-text")
CACHE = os.path.join(ROOT, "studio", ".quotes-cache")

APPEAR = re.compile(
    "脸|面孔|面容|面庞|五官|眼|眉|鼻|嘴|唇|牙|下巴|颧|额|耳|头发|发型|秃|胡|须|皮肤|肤色|脸色|苍白|黝黑|雀斑|皱纹|"
    "身材|个子|个头|身高|身形|高大|矮|瘦|胖|魁梧|结实|纤细|苗条|肩|手臂|双手|手指|腿|体型|体格|"
    "年纪|岁|年轻|苍老|衣|袍|裤|裙|靴|鞋|帽|制服|外套|披风|斗篷|腰带|腰布|穿|戴|服饰|装束|"
    "金属|光电眼|外壳|关节|叶突|声音|嗓|模样|样子|长相|外表|相貌|看来|看起来")
HEAD = re.compile(r"^第[一二三四五六七八九十百零〇\d]+[章部节篇]")
SECT = re.compile(r"^(\d{1,3}|[一二三四五六七八九十]{1,3})$")

PROMPT = """下面是小说《{title}》里提到「{name}」的段落，每段前面有编号 [n]。

人物：{zh}（{en}）{hint}

请找出直接描写这个人物本人的外貌、长相、身材、年龄感、衣着、声音的句子。
- 只摘原文：必须从段落里一字不差地复制一个连续片段，不改写、不补字、不加省略号。每条不超过 120 字。
- 描写别人的、心理活动、与外观无关的动作，都不要。
- 不确定是不是在描写这个人物，就不要。

只输出 JSON 数组，不要任何别的文字：
[{{"id": 段落编号, "quote": "原文片段", "kind": "长相|身材|衣着|声音|年龄|其他"}}]
没有就输出 []。

{paras}"""


def book(prefix):
    path = glob.glob(os.path.join(BOOKS, prefix + "-*.txt"))[0]
    title = re.sub(r"^\d+-银河帝国\d*：", "", os.path.basename(path))[:-4].split("_")[0]
    lines, where, chapter, section = [], [], "", ""
    for s in open(path, encoding="utf-8"):
        s = s.strip()
        if len(s) < 30 and HEAD.match(s):
            chapter, section = s.replace(" ", ""), ""
        elif SECT.match(s):
            section = s
        lines.append(s)
        where.append(chapter + ("§" + section if section else ""))
    return title, lines, where


def windows(lines, names):
    pat = re.compile("|".join(map(re.escape, names)))
    hits = [i for i, s in enumerate(lines) if pat.search(s)]
    first = set(hits[:3])
    out = []
    for i in hits:
        idx = [i]
        j = i + 1
        while len(idx) < 3 and j < len(lines) and j < i + 6:   # next two non-empty paragraphs
            if lines[j]:
                idx.append(j)
            j += 1
        text = "\n".join(lines[k] for k in idx)
        score = len(set(APPEAR.findall(text)))
        if score >= 2 or i in first:
            out.append({"lines": idx, "score": score + (3 if i in first else 0)})
    merged = []   # overlapping windows -> keep the better one
    for w in out:
        if merged and w["lines"][0] <= merged[-1]["lines"][-1]:
            if w["score"] > merged[-1]["score"]:
                merged[-1] = w
            continue
        merged.append(w)
    best = sorted(merged, key=lambda w: -w["score"])[:40]
    return sorted(best, key=lambda w: w["lines"][0])


def ask(prompt, llm):
    key = hashlib.sha1((llm + prompt).encode()).hexdigest()
    cp = os.path.join(CACHE, key + ".txt")
    if os.path.exists(cp):
        return open(cp, encoding="utf-8").read()
    if llm == "claude":
        with tempfile.TemporaryDirectory() as d:   # empty cwd: no project CLAUDE.md, no tools needed
            r = subprocess.run(["claude", "-p", "--model", "haiku", "--output-format", "text",
                                "--system-prompt", "你是严谨的文献摘录员，只输出 JSON。"],
                               input=prompt, capture_output=True, text=True, cwd=d, timeout=600)
        if r.returncode:
            raise RuntimeError(r.stderr[-500:])
        out = r.stdout
    else:
        body = json.dumps({"messages": [{"role": "user", "content": prompt}], "temperature": 0}).encode()
        req = urllib.request.Request(llm.rstrip("/") + "/v1/chat/completions", body, {"Content-Type": "application/json"})
        out = json.load(urllib.request.urlopen(req, timeout=600))["choices"][0]["message"]["content"]
    os.makedirs(CACHE, exist_ok=True)
    open(cp, "w", encoding="utf-8").write(out)
    return out


def parse(out):
    m = re.search(r"\[.*\]", out, re.S)
    try:
        return json.loads(m.group(0)) if m else []
    except json.JSONDecodeError:
        return []


def look(ch, fm, llm, books):
    found, dropped = [], 0
    for prefix in fm["books"]:
        title, lines, where = books[prefix]
        ws = windows(lines, fm["names"])
        if not ws:
            continue
        paras = "\n\n".join("[%d] %s" % (n, "\n".join(lines[k] for k in w["lines"])) for n, w in enumerate(ws))
        hint = "；这是一台机器人" if ch.get("robot") else ""
        if fm.get("label"):
            hint += "；本造型：" + fm["label"]
        prompt = PROMPT.format(title=title, name="」「".join(fm["names"]), zh=ch["zh"], en=ch["en"], hint=hint, paras=paras)
        for q in parse(ask(prompt, llm)):
            try:
                w = ws[int(q["id"])]
            except (KeyError, ValueError, IndexError, TypeError):
                dropped += 1
                continue
            quote = re.sub(r"\s+", "", str(q.get("quote", ""))).strip("…")
            line = next((k for k in w["lines"] if quote and quote in re.sub(r"\s+", "", lines[k])), None)
            if line is None:   # not verbatim: the model paraphrased or invented it
                dropped += 1
                continue
            found.append({"book": title, "chapter": where[line], "line": line + 1, "kind": q.get("kind", "其他"), "quote": quote})
    seen, uniq = set(), []
    for f in found:
        if f["quote"] not in seen:
            seen.add(f["quote"])
            uniq.append(f)
    return uniq, dropped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cast")
    ap.add_argument("--only", help="id or id:form, comma separated")
    ap.add_argument("--force", action="store_true", help="redo looks already in the output file")
    ap.add_argument("--llm", default="claude", help="'claude' (claude -p haiku) or an OpenAI-compatible base URL")
    ap.add_argument("-j", type=int, default=4, help="parallel LLM calls")
    a = ap.parse_args()
    cast = json.load(open(a.cast, encoding="utf-8"))
    outp = a.cast.replace("-cast.json", "-cast-quotes.json")
    done = json.load(open(outp, encoding="utf-8")) if os.path.exists(outp) else {}
    want = set(a.only.split(",")) if a.only else None
    jobs = []
    for ch in cast["characters"]:
        for fm in ch["forms"]:
            key = "%s:%s" % (ch["id"], fm["form"])
            if want and ch["id"] not in want and key not in want:
                continue
            if key in done and not a.force:
                continue
            jobs.append((key, ch, fm))
    books = {b: book(b) for b in sorted({b for _, _, fm in jobs for b in fm["books"]})}
    with cf.ThreadPoolExecutor(a.j) as ex:
        futs = {ex.submit(look, ch, fm, a.llm, books): key for key, ch, fm in jobs}
        for fu in cf.as_completed(futs):
            key = futs[fu]
            try:
                quotes, dropped = fu.result()
            except Exception as e:   # one look failing must not lose the others
                print("FAIL  %-20s %s" % (key, e), file=sys.stderr, flush=True)
                continue
            done[key] = quotes
            print("%-20s %2d quotes%s" % (key, len(quotes), ("  (%d not verbatim, dropped)" % dropped) if dropped else ""), flush=True)
            json.dump(done, open(outp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("->", outp)


if __name__ == "__main__":
    main()
