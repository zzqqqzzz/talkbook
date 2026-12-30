#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Grep the extracted book texts and show each hit with its book and chapter, for research/canon-facts.md.

    python3 -I tools/cite.py 12 '第零法则'            # book number (file prefix), regex
    python3 -I tools/cite.py 04 '铎丝.*头发' -n 5 -w 120
"""
import argparse, glob, os, re

ap = argparse.ArgumentParser()
ap.add_argument("book")
ap.add_argument("pattern")
ap.add_argument("-n", type=int, default=8, help="max hits")
ap.add_argument("-w", type=int, default=90, help="characters of context on each side")
ap.add_argument("--last", action="store_true", help="show the last hits instead of the first")
a = ap.parse_args()
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "research", "book-text")
path = glob.glob(os.path.join(root, a.book + "-*.txt"))[0]
title = re.sub(r"^\d+-银河帝国\d*：", "", os.path.basename(path))[:-4]
head = re.compile(r"^第[一二三四五六七八九十百零〇\d]+[章部节篇]")
sect = re.compile(r"^(\d{1,3}|[一二三四五六七八九十]{1,3})$")
chapter, section, hits = "", "", []
for ln, line in enumerate(open(path, encoding="utf-8"), 1):
    s = line.strip()
    if len(s) < 30 and head.match(s):
        chapter, section = s.replace(" ", ""), ""
    elif sect.match(s):
        section = s
    for m in re.finditer(a.pattern, s):
        hits.append("[%s · %s%s · L%d] …%s…" % (title, chapter, ("§" + section) if section else "", ln, s[max(0, m.start() - a.w):m.end() + a.w]))
for h in (hits[-a.n:] if a.last else hits[:a.n]):
    print(h, "\n")
print("(%d hits)" % len(hits))
