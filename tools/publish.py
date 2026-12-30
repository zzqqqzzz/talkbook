#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Publish a talkbook work to Historedia Studio (http://192.168.1.32:5300) for review, and pull back comments.

    python3 tools/publish.py foundation          # push state + media, then pull comments/answers
    python3 tools/publish.py foundation --pull   # pull only

The studio server (historedia-ai/video/studio/server.py) shows any folder under
~/historedia-studio/data/films/<slug>/ that has a state.json. This script writes that state.json for slug
talkbook-<work> and rsyncs the files it points at, keeping their project-relative paths:

  Script tab  scripts/<work>-ep*.md + works/<work>.md, joined into rundown.md
  People tab  assets/cast/<id>/<form>_full.png / _head.png, in cast-JSON order
  Keys tab    panels/<work>/**/*.png (scene panels, once they exist)
  Film tab    out/<work>/epN-<date>.mp4, the newest cut of each episode, one EP tab each
  Overview    steps derived from the project files; questions from studio/<work>-questions.json

Comments and answers you leave on the page land in the server's shared inbox.jsonl. The Historedia worker ignores
slugs it has no folder for, so talkbook items are only picked up here: they are appended to studio/inbox.jsonl
and answers are written into studio/<work>-questions.json.
"""
import argparse, datetime, glob, json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = os.environ.get("HISTOREDIA_STUDIO_HOST", "justinz@192.168.1.32")
REMOTE = "historedia-studio/data"
SITE = "http://192.168.1.32:5300"
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", "-o", "ServerAliveInterval=15"]


def p(*a):
    return os.path.join(ROOT, *a)


def load(path, default=None):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return default


def save(path, data):
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def rel(path):
    return os.path.relpath(path, ROOT)


def steps(work, cast, designs, keys, video):
    out = [{"name": "结构 / Structure", "state": "done" if os.path.exists(p("works", work + ".md")) else "todo",
            "detail": "works/%s.md" % work, "done": 1, "total": 1}]
    facts = open(p("research", "canon-facts.md"), encoding="utf-8").read() if os.path.exists(p("research", "canon-facts.md")) else ""
    ok, todo = len(re.findall(r"^- \[x\]", facts, re.M)), len(re.findall(r"^- \[ \]", facts, re.M))
    bad = len(re.findall(r"^- \[!\]", facts, re.M))   # checked, contradicts the draft, not yet fixed in the work file
    out.append({"name": "事实核实 / Canon facts", "state": "done" if ok and not todo and not bad else ("run" if ok else "todo"),
                "detail": "%d checked, %d open%s" % (ok + bad, todo, (", %d still contradict the draft" % bad) if bad else ""),
                "done": ok + bad, "total": ok + bad + todo})
    forms = sum(len(c["forms"]) for c in cast.get("characters", []))
    have = len(designs) // 2
    out.append({"name": "角色表 / Cast sheets", "state": "done" if forms and have >= forms else ("run" if have else "todo"),
                "detail": "%d of %d looks drawn (full-body + headshot)" % (have, forms), "done": have, "total": forms})
    eps = len(glob.glob(p("scripts", "%s-ep*.md" % work)))
    out.append({"name": "分集稿 / Episode scripts", "state": "done" if eps >= 6 else ("run" if eps else "todo"),
                "detail": "%d of 6 episodes" % eps, "done": eps, "total": 6})
    out.append({"name": "场景格 / Scene panels", "state": "run" if keys else "todo",
                "detail": "%d panels" % len(keys), "done": len(keys), "total": 0})
    out.append({"name": "成片 / Film", "state": "done" if video else "todo", "detail": video or "", "done": 0, "total": 0})
    return out


def script_panels(path):
    """{panel id: narration} from an episode script: the text after each 〔N-xx〕 marker, up to §7 (same rule as factcheck.py)."""
    body = open(path, encoding="utf-8").read().split("\n## 7.")[0]
    panels, cur = {}, None
    for line in body.splitlines():
        s = line.strip()
        if not s or s.startswith(("#", ">", "|", "---")) or re.fullmatch(r"（[^）]*）", s):
            continue
        for pid, seg in re.findall(r"〔(\d+-\d+[a-z]?)〕([^〔]*)", s) or [(None, s)]:
            if pid:
                cur = pid
            if cur:
                panels[cur] = panels.get(cur, "") + seg.replace("*", "").strip()
    return panels


def factchecks(stem):
    """{panel id: [verdicts]} from the DeepSeek reports scripts/reviews/<stem>-factcheck-*.json (tools/factcheck.py)."""
    out = {}
    for f in sorted(glob.glob(p("scripts", "reviews", stem + "-factcheck-*.json"))):
        if f.endswith("-resolved.json"):
            continue
        m = re.search(r"\[.*\]", open(f, encoding="utf-8").read(), re.S)
        try:
            items = json.loads(m.group(0)) if m else []
        except ValueError:
            continue
        for x in items:
            if isinstance(x, dict) and x.get("panel"):
                out.setdefault(x["panel"], []).append({k: str(x.get(k, "")) for k in ("verdict", "claim", "lines", "quote", "note")})
    # panels whose flags were dealt with after the check: <stem>-factcheck-resolved.json, {panel id: what was done}
    for f in glob.glob(p("scripts", "reviews", stem + "-factcheck-resolved.json")):
        for pid, note in (load(f, {}) or {}).items():
            for x in out.get(pid, []):
                if x["verdict"] in ("contradicted", "unsupported"):
                    x["resolved"] = note
    return out


def episodes(work):
    """[{ep: 'ep1', label: 'EP1 谁算「人类」'}] from the structure table in works/<work>.md (| EP1 | 标题 | ...)."""
    eps = []
    for m in re.finditer(r"^\|\s*EP(\d+)\s*\|\s*([^|]+?)\s*\|", open(p("works", work + ".md"), encoding="utf-8").read(), re.M):
        ep = "ep" + m.group(1)
        if ep not in [x["ep"] for x in eps]:
            eps.append({"ep": ep, "label": "EP%s %s" % (m.group(1), m.group(2))})
    return eps


def build(work, slug, stage):
    cast = load(p("assets", "%s-cast.json" % work), {"characters": []})
    files, designs = [], []
    for ch in cast.get("characters", []):
        for fm in ch["forms"]:
            for kind, label in (("full", "全身"), ("head", "头像")):
                f = p("assets", "cast", ch["id"], "%s_%s.png" % (fm["form"], kind))
                if os.path.exists(f):
                    cap = "%s · %s%s · %s" % (ch["id"] if fm["form"] == "main" else "%s:%s" % (ch["id"], fm["form"]),
                                              ch["zh"], (" " + fm["label"]) if fm.get("label") else "", label)
                    designs.append({"file": rel(f), "caption": cap, "v": int(os.path.getmtime(f))})
                    files.append(rel(f))
    # People tab as a table: one row per look, with what the novels say it looks like (tools/cast_quotes.py)
    quotes = load(p("assets", "%s-cast-quotes.json" % work), {})
    order = {"长相": 0, "身材": 1, "年龄": 2, "衣着": 3, "声音": 4}
    cast_rows = []
    for ch in cast.get("characters", []):
        for fm in ch["forms"]:
            key = "%s:%s" % (ch["id"], fm["form"])
            img = {}
            for kind in ("full", "head"):
                f = p("assets", "cast", ch["id"], "%s_%s.png" % (fm["form"], kind))
                if os.path.exists(f):
                    img[kind] = {"file": rel(f), "v": int(os.path.getmtime(f))}
            qs = [q for q in quotes.get(key, [])
                  if not (q.get("kind") == "声音" and len(q["quote"]) <= 10 and q["quote"][-1] in "说道问")]   # bare speech tags
            qs.sort(key=lambda q: (order.get(q.get("kind"), 5), q["book"], q["line"]))
            cast_rows.append({"key": key, "name": ch["zh"], "label": fm.get("label", ""), "en": ch["en"],
                              "canon": ch.get("canon", ""), "prompt": fm["appearance"], **img,
                              "quotes": [{"kind": q.get("kind", ""), "quote": q["quote"],
                                          "src": "%s %s L%d" % (q["book"], q["chapter"], q["line"])} for q in qs]})
    # Keys tab as a table: one row per panel of each episode spec, with its narration, checklist and check result
    key_rows = []
    for spec_path in sorted(glob.glob(p("panels", work, "ep*.json"))):
        if spec_path.endswith("-checks.json"):
            continue
        ep = os.path.basename(spec_path)[:-5]
        spec = load(spec_path, {"panels": []})
        record = load(p("panels", work, ep + "-checks.json"), {})
        for pn in spec.get("panels", []):
            ck = pn.get("checks", {})
            rec = record.get(pn["id"], {})
            pick = next((t for t in rec.get("tries", []) if t.get("file") == rec.get("pick")), {})
            answers = {str(x.get("id")): x for x in pick.get("items", [])}
            items = []
            for kind, tag in (("must", "M"), ("should", "S"), ("must_not", "N")):
                for i, text in enumerate(ck.get(kind, []), 1):
                    a = answers.get("%s%d" % (tag, i))
                    items.append({"kind": kind, "text": text, "ok": a.get("ok") if a else None, "why": a.get("why", "") if a else ""})
            f = p("panels", work, ep, pn["id"] + ".png")
            row = {"id": pn["id"], "ep": ep, "narration": ck.get("narration", ""), "count": ck.get("count", {}),
                   "items": items, "status": rec.get("status", "todo"), "tries": len(rec.get("tries", [])),
                   "reasons": pick.get("reasons", []), "manual": rec.get("manual", "")}
            if os.path.exists(f):
                row.update(file=rel(f), v=int(os.path.getmtime(f)))
            key_rows.append(row)
    # Episodes with a script but no panel spec yet: one row per 〔N-xx〕 with its narration, so the script can be
    # reviewed panel by panel before anything is drawn. DeepSeek fact-check verdicts go on every row that has them.
    drawn = {r["ep"] for r in key_rows}
    scripts = {}
    for sc in glob.glob(p("scripts", "%s-ep*.md" % work)):
        m = re.search(r"-ep(\d+)", os.path.basename(sc))
        if m:
            scripts["ep" + m.group(1)] = sc
    facts = {}
    for ep, sc in sorted(scripts.items()):
        stem = os.path.splitext(os.path.basename(sc))[0]
        facts.update(factchecks(stem))
        if ep not in drawn:
            for pid, text in script_panels(sc).items():
                key_rows.append({"id": pid, "ep": ep, "narration": text, "count": {}, "items": [], "status": "script",
                                 "tries": 0, "reasons": []})
    for r in key_rows:
        if r["id"] in facts:
            r["facts"] = facts[r["id"]]
    eps = episodes(work)
    for ep in sorted({r["ep"] for r in key_rows} - {x["ep"] for x in eps}):
        eps.append({"ep": ep, "label": ep.upper()})
    for x in eps:
        x["script"] = rel(scripts[x["ep"]]) if x["ep"] in scripts else ""
        x["drawn"] = x["ep"] in drawn
    keys = []
    for k in sorted(glob.glob(p("panels", work, "**", "*.png"), recursive=True)):
        keys.append({"file": rel(k), "caption": rel(k)[len("panels/%s/" % work):-4], "v": int(os.path.getmtime(k))})
        files.append(rel(k))
    vids = sorted(glob.glob(p("out", work, "*.mp4")), key=os.path.getmtime)
    video = rel(vids[-1]) if vids else None
    # Film tab: the newest cut of each episode (out/<work>/epN-<date>.mp4), one EP tab each
    cuts = {}
    for v in vids:
        m = re.match(r"(ep\d+)-\d{8}\.mp4$", os.path.basename(v))
        if m:
            cuts[m.group(1)] = v   # vids is oldest first, so the newest cut wins
    videos = [{"ep": ep, "label": ep.upper(), "video": rel(v),
               "updated": datetime.datetime.fromtimestamp(os.path.getmtime(v)).strftime("%Y-%m-%d %H:%M")}
              for ep, v in sorted(cuts.items(), key=lambda kv: int(kv[0][2:]))]
    files += [x["video"] for x in videos]
    if video:
        files.append(video)
    # Script tab: the episode scripts (outlines first, in episode order), then the work file, as one rundown.md
    parts = []
    for sc in sorted(glob.glob(p("scripts", "%s-ep*.md" % work))):
        parts.append(open(sc, encoding="utf-8").read())
    parts.append(open(p("works", work + ".md"), encoding="utf-8").read())
    open(os.path.join(stage, "rundown.md"), "w", encoding="utf-8").write("\n\n---\n\n".join(parts))
    rundown = "rundown.md"
    questions = load(p("studio", "%s-questions.json" % work), [])
    for q in questions:
        for o in q.get("options", []):
            if o.get("media") and os.path.exists(p(o["media"])):
                files.append(o["media"])
    thumb = next((d["file"] for d in designs if d["file"].endswith("_full.png")), None)
    st = {"slug": slug, "title": "Talkbook · %s" % (cast.get("title") or work), "host": "旁白 narrator",
          "updated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "running": [],
          "steps": steps(work, cast, designs, keys, video), "chapters": [],
          "log": load(p("studio", "%s-log.json" % work), []), "thread": [], "youtube": None, "manual": True,
          "questions": questions,
          "files": {"rundown": rundown, "designs": designs, "cast": cast_rows, "key_rows": key_rows, "episodes": eps, "keys": keys, "voices": [], "thumbnail": thumb,
                    "video": video, "videos": videos, "vtt": None}}
    # Unlike sync.py, no step is marked "wait" for an open question: talkbook questions are not tied to a step,
    # and labelling an unrelated step "Waiting on you" misled (2026-12-19). Open questions show under "Needs you".
    save(os.path.join(stage, "state.json"), st)
    return st, files


def rsync(src_root, rel_files, dest):
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt") as fh:
        fh.write("\n".join(sorted(set(rel_files))) + "\n")
        lst = fh.name
    try:
        subprocess.run(["rsync", "-a", "--timeout=60", "-e", " ".join(SSH), "--files-from=" + lst, src_root + "/",
                        "%s:%s/" % (HOST, dest)], check=True, timeout=1800)
    finally:
        os.unlink(lst)


def push(work):
    slug = "talkbook-" + work
    stage = p("studio", ".stage", slug)
    os.makedirs(stage, exist_ok=True)
    st, files = build(work, slug, stage)
    dest = "%s/films/%s" % (REMOTE, slug)
    subprocess.run(SSH + [HOST, "mkdir -p %s" % dest], check=True, timeout=60)
    rsync(ROOT, files, dest)
    rsync(stage, ["rundown.md"], dest)
    rsync(stage, ["state.json"], dest)   # state.json last, so the page never points at a missing file
    print("pushed %d files -> %s/film/%s" % (len(set(files)), SITE, slug))
    return st


def pull(work):
    """Copy talkbook-* items from the server inbox into studio/inbox.jsonl; record answers in the questions file."""
    r = subprocess.run(SSH + [HOST, "cat %s/inbox.jsonl 2>/dev/null || true" % REMOTE],
                       capture_output=True, check=True, timeout=60)
    mine = []
    for line in r.stdout.decode().splitlines():
        try:
            it = json.loads(line)
        except ValueError:
            continue
        if str(it.get("slug", "")).startswith("talkbook-"):
            mine.append(it)
    local = p("studio", "inbox.jsonl")
    seen = set()
    if os.path.exists(local):
        for line in open(local, encoding="utf-8"):
            try:
                seen.add(json.loads(line)["id"])
            except (ValueError, KeyError):
                pass
    new = [it for it in mine if it["id"] not in seen]
    with open(local, "a", encoding="utf-8") as fh:
        for it in new:
            fh.write(json.dumps(it, ensure_ascii=False) + "\n")
    qp = p("studio", "%s-questions.json" % work)
    qs = load(qp, [])
    changed = False
    for it in new:
        print("inbox:", json.dumps(it, ensure_ascii=False))
        if it.get("type") == "answer" and it.get("slug") == "talkbook-" + work:
            for q in qs:
                if q["id"] == it["qid"] and not q.get("answer"):
                    q["answer"] = {"value": it["value"], "note": it.get("note", ""), "ts": it["ts"], "inbox": it["id"]}
                    changed = True
    if changed:
        save(qp, qs)
    if not new:
        print("inbox: nothing new")
    return new, changed


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("work", help="e.g. foundation (works/<work>.md)")
    ap.add_argument("--pull", action="store_true", help="only pull comments and answers")
    a = ap.parse_args()
    if not os.path.exists(p("works", a.work + ".md")):
        raise SystemExit("no works/%s.md" % a.work)
    if a.pull:
        _, changed = pull(a.work)
        if changed:
            push(a.work)   # show the answer as recorded
        return
    pull(a.work)   # first, so answers given on the page show as answered in this push
    push(a.work)


if __name__ == "__main__":
    main()
