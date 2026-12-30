#!/usr/bin/env python3
"""Spacecraft design sheets for cast entries marked "ship": true (Z-Image Turbo on the 4090 ComfyUI).

  python3 tools/gen_ships.py assets/foundation-cast.json [--only cruiser,trader:landed] [--seeds 31,32,33] [--force]

Each form is drawn once per seed into assets/cast/<id>/cand/<form>-<seed>.png; copy the one you pick to
assets/cast/<id>/<form>_full.png (what the People tab shows). gen_cast.py skips ships: a ship has no headshot.
Why ships are cast entries at all: the panels drew sea warships and liners hanging in the sky (EP4, 2026-12-23);
a fixed design, quoted into every panel by its ref, keeps them spacecraft and keeps one class looking the same.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_cast import zimage, render

FIGURE_CLAUSES = ("realistic adult anatomy and proportions, ", "careful realistic facial features, ")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cast")
    ap.add_argument("--only", default="")
    ap.add_argument("--seeds", default="31,32,33")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    cast = json.load(open(a.cast, encoding="utf-8"))
    style = cast["style"]
    for c in FIGURE_CLAUSES:
        style = style.replace(c, "")
    only = set(x for x in a.only.split(",") if x)
    out = os.path.join(os.path.dirname(os.path.abspath(a.cast)), "cast")
    for ch in cast["characters"]:
        if not ch.get("ship"):
            continue
        for fm in ch["forms"]:
            key = "%s:%s" % (ch["id"], fm["form"])
            if only and ch["id"] not in only and key not in only:
                continue
            d = os.path.join(out, ch["id"], "cand")
            os.makedirs(d, exist_ok=True)
            where = ("a few tiny figures stand near it for scale, plain flat warm light-grey background" if "landed" in fm["form"]
                     else "floating in black space with a few stars")
            prompt = "%s. Spacecraft design sheet: a single spacecraft shown whole in three-quarter side view, %s. %s." % (
                style, where, fm["appearance"])
            for seed in [int(s) for s in a.seeds.split(",")]:
                dest = os.path.join(d, "%s-%d.png" % (fm["form"], seed))
                if a.force or not os.path.exists(dest):
                    t = render(zimage(prompt, 1344, 768, seed, "talkbook_ship"), dest)
                    print("%-16s seed %d %5.1fs  %s" % (key, seed, t, dest), flush=True)


if __name__ == "__main__":
    main()
