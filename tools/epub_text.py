#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Split the Chinese box-set epub into one plain-text file per book, for grepping during fact checks.

    python3 -I tools/epub_text.py works/foundation_Isaac_Asimov.epub research/book-text

Books are cut at the top-level navPoints of toc.ncx (one per book in this set). Output: NN-<title>.txt, paragraphs one per line.
Local reference only: never publish these files.
"""
import html, os, re, sys, zipfile, posixpath

src, out = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(src)
opf_path = next(n for n in z.namelist() if n.endswith(".opf"))
base = posixpath.dirname(opf_path)
opf = z.read(opf_path).decode("utf-8")
items = dict(re.findall(r'<item[^>]*id="([^"]+)"[^>]*href="([^"]+)"', opf))
items.update({i: h for h, i in re.findall(r'<item[^>]*href="([^"]+)"[^>]*id="([^"]+)"', opf)})
spine = [posixpath.join(base, items[i]) for i in re.findall(r'<itemref[^>]*idref="([^"]+)"', opf)]

ncx = z.read(next(n for n in z.namelist() if n.endswith(".ncx"))).decode("utf-8")
books, depth = [], 0
for m in re.finditer(r'<navPoint|</navPoint>|<text>([^<]*)</text>\s*</navLabel>\s*<content src="([^"#]+)', ncx):
    s = m.group(0)
    if s == "<navPoint":
        depth += 1
    elif s == "</navPoint>":
        depth -= 1
    elif depth == 1:
        books.append((m.group(1).strip(), posixpath.join(base, m.group(2))))

starts = {href: i for i, (_, href) in enumerate(books)}
os.makedirs(out, exist_ok=True)
cur, buf = None, {}
for href in spine:
    if href in starts:
        cur = starts[href]
    if cur is None:
        continue
    t = z.read(href).decode("utf-8", "replace")
    t = re.sub(r"(?is)<(script|style|head).*?</\1>", "", t)
    t = re.sub(r"(?i)</(p|div|h\d|li)>|<br\s*/?>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    buf.setdefault(cur, []).append("\n".join(l.strip() for l in t.splitlines() if l.strip()))
for i, (title, _) in enumerate(books):
    name = "%02d-%s.txt" % (i + 1, re.sub(r'[\\/:*?"<>|（）() ]+', "_", title).strip("_"))
    text = "\n".join(buf.get(i, []))
    open(os.path.join(out, name), "w", encoding="utf-8").write(text)
    print("%-60s %8d chars" % (name, len(text)))
