#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Draw the comic panels of one episode from panels/<work>/<ep>.json, check each against its checklist,
keep the first candidate that passes.

Spec: {"size": [1344, 768], "panels": [{"id": "1-12", "refs": ["robbie", "gloria"], "scene": "...",
        "desc": {"gloria": "..."}, "checks": {...}}]}
  refs   -- cast looks (id or id:form) in the panel; their cast description is added to the prompt
  desc   -- per-panel override of a look's description: cast sheets carry poses and expressions
            ("helmet tucked under his arm", "bright grin") that are wrong in many scenes
  checks -- acceptance checklist, judged by tools/check_panels.py

    python3 tools/gen_panels.py foundation ep1 --only 1-12 -n 8      # up to 8 tries, stop at the first pass
    python3 tools/gen_panels.py foundation ep1 --no-check -n 4        # just draw 4 candidates

Candidates: studio/panel-candidates/<work>/<ep>/<id>.tN.png (not published).
Accepted:   panels/<work>/<ep>/<id>.png, and the record in panels/<work>/<ep>-checks.json, which
            tools/publish.py shows in the studio's Keys tab. If nothing passes, the candidate with the fewest
            failures becomes <id>.png and the record says so -- the page marks it as not accepted.

Two ways to draw:
  panel has "imgs" + "edit" -- Qwen-Image-Edit 2509 with up to 3 reference images (user rule 2026-12-27: people, recurring
       props and places come from their baseline image, the prompt never describes looks). imgs entries:
       "id" / "id:form"         assets/cast/<id>/<form>_full.png   (form defaults to main)
       "id:form:head"           the headshot
       "comp"                   studio/baseline/comp/<ep>/<panel>.png, an earlier drawing kept for its composition
       "comp:b"                 studio/baseline/comp/<ep>/<panel>b.png, a border-free crop or a good intermediate drawing
       In "edit" call them image 1, image 2, image 3, in that order.
  otherwise                 -- Z-Image Turbo from text: scenery and symbols without a baseline.
"""
import argparse, concurrent.futures as cf, json, os, shutil, sys, threading, zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_cast import zimage, render, comfy, build_keyframe   # noqa: E402  same ComfyUI client and workflow as the cast
from check_panels import judge        # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TAIL = ("Wide cinematic comic-book panel, strong composition, expressive lighting. "
        "No text, no lettering, no captions, no speech bubbles, no signs with writing, no badges, no watermark.")
T2I_TMPL = "{style}. {scene} {cast} " + TAIL
LOCK = threading.Lock()
FIGURE_CLAUSES = (", realistic adult anatomy and proportions", ", careful realistic facial features")


def look(cast, ref):
    cid, _, form = ref.partition(":")
    ch = next(c for c in cast["characters"] if c["id"] == cid)
    fm = next(f for f in ch["forms"] if f["form"] == form) if form else \
        next((f for f in ch["forms"] if f["form"] == "main"), ch["forms"][0])
    return ch, fm


def prompt_for(cast, p):
    over = p.get("desc", {})
    desc = []
    for ref in p.get("refs", []):
        ch, fm = look(cast, ref)
        desc.append("%s: %s." % (ch["en"], over.get(ref) or over.get(ch["id"]) or fm["appearance"]))
    style = cast["style"]
    if not any(not look(cast, r)[0].get("ship") for r in p.get("refs", [])):   # no refs, or spacecraft only
        # no cast character in the panel: the style's figure clauses ("realistic adult anatomy", "careful realistic facial
        # features") make Z-Image invent a big foreground person in pure scenery / symbol panels -- drop them there
        for clause in FIGURE_CLAUSES:
            style = style.replace(clause, "")
    return T2I_TMPL.format(style=style, scene=p["scene"], cast=" ".join(desc))


EDIT_TAIL = (" Same comic art style as the reference images: clean ink linework, flat colours. One single continuous picture "
             "filling the whole frame, not split into panels, no border, no black bars. No text, no lettering, no speech bubbles.")
EDIT_NEG = ("photograph, photorealistic, 3d render, duplicate person, extra limbs, deformed hands, distorted face, split panels, "
            "border, black bars, text, watermark, signature, speech bubble, blurry, low quality")


def ref_file(ep, pid, name):
    if name.split(":")[0] == "comp":
        return os.path.join(ROOT, "studio", "baseline", "comp", ep, pid + name[5:] + ".png")
    parts = name.split(":")
    form = parts[1] if len(parts) > 1 else "main"
    return os.path.join(ROOT, "assets", "cast", parts[0], "%s_%s.png" % (form, parts[2] if len(parts) > 2 else "full"))


def edit_wf(ep, p, size, seed):
    names = []
    for n in p["imgs"]:
        f = ref_file(ep, p["id"], n)     # own folder per file: many files share the name main_full.png
        names.append(comfy.upload(f, subfolder="talkbook/%s-%s" % (os.path.basename(os.path.dirname(f)), ep)))
    wf = build_keyframe(names[0], p["edit"] + EDIT_TAIL, size[0], size[1], seed, steps=20, cfg=2.5,
                        ref2=names[1] if len(names) > 1 else None, lora=False, neg=EDIT_NEG, prefix="talkbook_panel")
    if len(names) > 2:
        wf["44"] = {"class_type": "LoadImage", "inputs": {"image": names[2]}}
        for k in ("34", "35"):
            wf[k]["inputs"]["image3"] = ["44", 0]
    return wf


def run_panel(a, cast, p, size, cand_dir, out_dir, record, rec_path):
    if p.get("reuse"):                  # a finished panel of an earlier episode, copied as it is
        shutil.copy(os.path.join(ROOT, p["reuse"]), os.path.join(out_dir, p["id"] + ".png"))
        with LOCK:
            record[p["id"]] = {"status": "manual", "manual": p.get("note") or "沿用旧画 " + p["reuse"], "pick": p["reuse"], "tries": [], "llm": ""}
            json.dump(record, open(rec_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        return
    base = zlib.crc32(("%s:%s" % (a.ep, p["id"])).encode()) + a.seed
    prompt = None if p.get("imgs") else prompt_for(cast, p)
    tries = []
    for k in range(1, a.n + 1):
        f = os.path.join(cand_dir, "%s.t%d.png" % (p["id"], k + a.seed))
        if not os.path.exists(f) or a.force:
            seed = (base + 1000 * k) & 0xFFFFFFFF
            render(edit_wf(a.ep, p, size, seed) if p.get("imgs") else zimage(prompt, size[0], size[1], seed, "talkbook_panel"), f)
        if a.no_check:
            tries.append({"file": os.path.relpath(f, ROOT)})
            continue
        r = judge(p, f, a.llm)
        tries.append({"file": os.path.relpath(f, ROOT), "verdict": r["verdict"], "reasons": r.get("reasons", []),
                      "should_missed": r.get("should_missed", []), "items": r.get("answer", {}).get("items", [])})
        print("%-6s t%-2d %-5s %s" % (p["id"], k + a.seed, r["verdict"], "; ".join(r.get("reasons", []))[:150]), flush=True)
        if r["verdict"] == "pass":
            break
    if a.no_check:
        return
    passed = [t for t in tries if t["verdict"] == "pass"]
    best = passed[0] if passed else min((t for t in tries if t["verdict"] != "error"), key=lambda t: len(t["reasons"]), default=None)
    if best:
        shutil.copy(os.path.join(ROOT, best["file"]), os.path.join(out_dir, p["id"] + ".png"))
    with LOCK:
        old = record.get(p["id"], {}).get("tries", [])
        record[p["id"]] = {"status": "pass" if passed else "fail", "pick": best["file"] if best else None,
                           "tries": old + tries, "llm": a.llm}
        json.dump(record, open(rec_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)   # after each panel, so progress can be published


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work")
    ap.add_argument("ep")
    ap.add_argument("--only", help="panel ids, comma separated")
    ap.add_argument("-n", type=int, default=8, help="max candidates per panel (default 8)")
    ap.add_argument("--no-check", action="store_true", help="draw n candidates without checking")
    ap.add_argument("--llm", default="claude:haiku", help="checker, see tools/check_panels.py")
    ap.add_argument("--seed", type=int, default=0, help="offset the tries, to reroll a panel")
    ap.add_argument("--force", action="store_true", help="redraw candidates already on disk")
    ap.add_argument("-j", type=int, default=4, help="panels in parallel (ComfyUI still draws one at a time)")
    a = ap.parse_args()
    cast = json.load(open(os.path.join(ROOT, "assets", "%s-cast.json" % a.work), encoding="utf-8"))
    spec_path = os.path.join(ROOT, "panels", a.work, a.ep + ".json")
    spec = json.load(open(spec_path, encoding="utf-8"))
    cand_dir = os.path.join(ROOT, "studio", "panel-candidates", a.work, a.ep)
    out_dir = os.path.join(ROOT, "panels", a.work, a.ep)
    os.makedirs(cand_dir, exist_ok=True)
    os.makedirs(out_dir, exist_ok=True)
    rec_path = os.path.join(ROOT, "panels", a.work, a.ep + "-checks.json")
    record = json.load(open(rec_path, encoding="utf-8")) if os.path.exists(rec_path) else {}
    want = set(a.only.split(",")) if a.only else None
    todo = [p for p in spec["panels"] if not want or p["id"] in want]
    with cf.ThreadPoolExecutor(a.j) as ex:
        futs = {ex.submit(run_panel, a, cast, p, spec.get("size", [1344, 768]), cand_dir, out_dir, record, rec_path): p["id"] for p in todo}
        for fu in cf.as_completed(futs):
            try:
                fu.result()
            except Exception as e:        # one panel failing (ComfyUI down, checker error) must not stop the others
                print("%-6s ERROR %s: %s" % (futs[fu], type(e).__name__, e), flush=True)
    if not a.no_check:
        for p in todo:
            r = record.get(p["id"], {})
            print("%-6s %-4s after %d tries  %s" % (p["id"], r.get("status"), len(r.get("tries", [])), r.get("pick")))


if __name__ == "__main__":
    main()
