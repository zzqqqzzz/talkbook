#!/usr/bin/env python3
"""factcheck.py for the classic tales (book numbers c01..c08): same tool and options, but its prompt no longer says
the book is Asimov's 读客版, and it tells the model the source is classical / vernacular Chinese in traditional characters.

    python3 tools/factcheck_classic.py scripts/classic-ep1-….md c01 --panels 1-01:1-06

factcheck.py itself is not changed: the text is swapped when it is loaded.
"""
import os

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "factcheck.py")
src = open(path, encoding="utf-8").read()
old = "下面是阿西莫夫《{title}》读客版（叶李华等译）的全文，每行前面是行号（L数字）。"
new = ("下面是中国古典小说《{title}》的全文（繁体原文，文言或早期白话），每行前面是行号（L数字）。"
       "旁白是现代汉语转述，请先准确理解原文再判断。")
if src.count(old) != 1:
    raise SystemExit("factcheck.py's prompt has changed: update `old` in factcheck_classic.py")
exec(compile(src.replace(old, new), path, "exec"), {"__name__": "__main__", "__file__": path})
