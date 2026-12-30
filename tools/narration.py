#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Script -> narration units: one sentence each, for TTS (one call per unit) and for the cut.

    python3 tools/narration.py scripts/foundation-ep1-who-is-human.md panels/foundation/ep1.json -o studio/ep1-narration.json

Reads the narration sections of the script (up to "## 7."), and for every sentence records
  panel spans  -- which panel(s) it plays over; a panel that switches mid-sentence (1-12b at 「半秒钟后」)
                  gets a span starting at that character, timed proportionally in the cut
  pause        -- silence before it (「（停两秒）」= 2 s, 「静三秒」= 3 s, 「静一拍」「停一拍」= 1 s, new paragraph / panel = short gap)
  sub          -- subtitle text, with the English first-mention gloss from script §7 added once
  say          -- what the voice reads (RB-34 -> RB三十四); no_sub for the two book quotes (script rule)
Panel switch points come from panels/<work>/<ep>.json: a split panel's checks.narration starts with the
text where the picture changes.
"""
import argparse, json, re

# script §7 「首现英文」: gloss added in the subtitles at the first mention, never spoken
GLOSS = [("机器人学三大法则", "Three Laws of Robotics"), ("银河帝国", "Galactic Empire"), ("《我，机器人》", "I, Robot"),
         ("机器人心理学家", "robopsychologist"), ("苏珊·凯文", "Susan Calvin"), ("《小机》", "Robbie"), ("葛洛莉雅", "Gloria"),
         ("美国机器人公司", "U.S. Robots"), ("《转圈圈》", "Runaround"), ("鲍尔", "Powell"), ("多诺凡", "Donovan"),
         ("速必敌", "Speedy"), ("厄比", "Herbie"), ("兰宁", "Lanning"), ("玻格特", "Bogert"), ("艾席", "Ashe"),
         ("《骗子！》", "Liar!"), ("机体", "the Machines"), ("世界总协", "World Co-ordinator"), ("史蒂芬·拜尔莱", "Stephen Byerley"),
         ("人本协会", "Society for Humanity"), ("外围世界", "Outer Worlds"), ("太空族", "Spacers"), ("太空城", "Spacetown"),
         ("以利亚·贝莱", "Elijah Baley"), ("萨顿", "Sarton"), ("机·丹尼尔·奥利瓦", "R. Daneel Olivaw")]
SAY = [("RB-34", "RB三十四"), ("园丁长", "园丁掌"), ("钚", "布")]   # 园丁长 读 zhǎng；钚 读 bù
QUOTES = ("“骗子！”", "“机体不得伤害人类整体……”")       # EP1: spoken with their source, never subtitled (script header)


def script_gloss(md):
    """script §7 「### 首现英文」: 'zh（English，note）· …' -> [(zh, en)], and {panel: [(zh, en)]} for glosses the
    script pins to a panel ('《裸阳》（*The Naked Sun*，2-08 转入该作时括注）': a book title that is never spoken)"""
    m = re.search(r"### 首现英文[^\n]*\n+(.+)", md)
    if not m:
        return None, {}
    plain, pinned = [], {}
    for item in re.split(r"·\s+", m.group(1)):          # "· " separates entries; "哈里·谢顿" stays one name
        g = re.match(r"\s*(.+?)（(.+)）\s*$", item.strip())
        if not g:
            continue
        zh, en = g.group(1).split("／")[0], g.group(2).replace("*", "")
        pin = re.search(r"，\s*(\d+-\d+[a-z]?)\s*(转入该作时括注)?$", en)
        en = en.split("，")[0].strip()
        if pin:
            pinned.setdefault(pin.group(1), []).append((zh, en))
        else:
            plain.append((zh, en))
    return plain, pinned


def script_quotes(md):
    """the book quote(s) named in the script header: 「…」 after 原文引用 -- read aloud, never subtitled"""
    m = re.search(r"^>\s*原文引用[^「\n]*「([^」\n]+)」", md, re.M)
    return (m.group(1),) if m else ()
SPLIT_LONG = 56                                       # longer sentences are also split at ；/：


def sentences(text):
    out, cur, depth = [], "", 0
    for i, ch in enumerate(text):
        cur += ch
        depth += (ch == "《") - (ch == "》")      # never split inside a title: 《骗子！》
        nxt = text[i + 1] if i + 1 < len(text) else ""
        if depth:
            continue
        if ch in "。！？" and nxt not in "”’」）》":
            out.append(cur); cur = ""
        elif ch in "”" and cur.rstrip("”")[-1:] in "。！？…":
            out.append(cur); cur = ""
    if cur.strip():
        out.append(cur)
    res = []
    for s in out:
        if len(s) > SPLIT_LONG:
            parts = re.split(r"(?<=[；：])", s)
            res += [p for p in parts if p]
        else:
            res.append(s)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("spec")
    ap.add_argument("-o", "--out", required=True)
    a = ap.parse_args()
    full = open(a.script, encoding="utf-8").read()
    gloss, pinned = script_gloss(full)
    spoken = full.split("## 7.")[0]
    gloss = gloss if gloss is not None else GLOSS
    quotes = script_quotes(full) or QUOTES
    md = full.split("\n## 7.")[0]
    md = md[md.index("\n## 1."):]
    spec = json.load(open(a.spec, encoding="utf-8"))
    order = [p["id"] for p in spec["panels"]]
    MK = r"〔(\d+-\d+[a-z]?)〕"
    markers = set(re.findall(MK, md))
    # panels split inside one script marker (not markers themselves): the text where each later part starts
    starts, next_panel = {}, None
    for p in spec["panels"]:
        head = p["checks"]["narration"].replace("（下一集预告）", "")
        m = re.match(r"(\d+-\d+)([a-z])$", p["id"])
        if m and m.group(2) != "a" and p["id"] not in markers:
            starts.setdefault(m.group(1), []).append((p["id"], head[:6]))
        if head.startswith("下一集") and p["id"] not in markers:
            next_panel = p["id"]
    pinned_done = set()
    units, panel, pending_pause, seen = [], None, 0.0, set()
    for line in md.split("\n"):
        line = line.strip()
        if not line or line.startswith(("#", ">", "|", "---")):
            continue
        line = line.replace("**", "")
        para_pause = 0.6
        cue_only = not re.sub(r"（[^）]*）", "", line).strip()
        for cue in re.findall(r"（([^）]*)）", line):
            sec = re.search(r"[停静]([一两二三四五十])秒", cue)
            if sec:
                pending_pause += {"一": 1, "两": 2, "二": 2, "三": 3, "四": 4, "五": 5, "十": 10}[sec.group(1)]
            elif "一拍" in cue:                  # 静一拍 / 停一拍
                if cue_only:
                    pending_pause += 1.0      # a cue on a line of its own: the silence goes before the next line
                else:
                    para_pause += 1.0
        line = re.sub(r"（[^）]*）", "", line).strip()
        if not line:
            continue
        if line.startswith("下一集：") and next_panel:
            panel = next_panel
        for q in quotes:                         # a quote after 「…是这么写的：」 is its own unit, so it can go unsubtitled
            line = line.replace("：" + q, "：\n" + q)
        pieces = re.split(MK, line.replace("\n", "〔〕"))
        first = True
        for k, piece in enumerate(pieces):
            if k % 2 == 1:
                mk = piece
                # a marker with no panel of its own (EP1 1-02/1-03 play over 1-01) keeps the current panel
                panel = mk if mk in order else (mk + "a" if mk + "a" in order else panel)
                continue
            for s in [x for part in piece.split("〔〕") for x in sentences(part.strip())]:
                spans = [(panel, 0)]
                base = panel.rstrip("abc") if re.search(r"[a-c]$", panel) else panel
                for pid, head in starts.get(base, []):
                    j = s.find(head)
                    if j >= 0:
                        spans.append((pid, j)); panel = pid
                spans = [sp for n, sp in enumerate(spans) if not (sp[1] == 0 and n + 1 < len(spans) and spans[n + 1][1] == 0)]
                sub = None if s.strip() in quotes else s
                if sub:
                    for zh, en in gloss:
                        if zh in seen:
                            continue
                        # full name; the surname only when the narration never says the full name
                        for key in [zh] if zh in spoken else [zh.split("·")[-1]]:
                            if key in sub:
                                seen.add(zh)
                                sub = sub.replace(key, "%s（%s）" % (key, en), 1)
                                break
                    if panel in pinned and panel not in pinned_done:   # unspoken book title: shown once on that panel
                        pinned_done.add(panel)
                        sub = re.sub(r"[。！？]$", "", sub) + "".join("（%s %s）" % (zh, en) for zh, en in pinned[panel])
                        seen.update(zh for zh, _ in pinned[panel])
                say = s
                for x, y in SAY:
                    say = say.replace(x, y)
                pause = 0.35 + (para_pause if first else 0) + pending_pause
                pending_pause = 0.0; first = False
                units.append({"id": "u%03d" % (len(units) + 1), "text": s, "say": say, "sub": sub,
                              "spans": [{"panel": p, "at": j} for p, j in spans], "pause": round(pause, 2)})
    units[0]["pause"] = 0.8
    json.dump({"units": units, "panels": order}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    used = []
    for u in units:
        for sp in u["spans"]:
            if not used or used[-1] != sp["panel"]:
                used.append(sp["panel"])
    print(len(units), "units,", sum(len(u["text"]) for u in units), "chars; panels used", len(set(used)), "of", len(order))
    print("missing:", [p for p in order if p not in used], " out of order:", used != [p for p in order if p in used])


if __name__ == "__main__":
    main()
