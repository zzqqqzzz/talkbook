#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Listen back to every narration unit with whisper (whisper-cli, ~1 GB RAM -- speech recognition, not TTS)
and flag the ones to retake: the transcript doesn't match the text, or the speaking rate is off
(a stall, a repeated phrase, a cut-off ending).

    python3 tools/check_voice.py studio/ep1-narration.json studio/voice/ep1 [--only u001,u002]

Writes studio/voice/<ep>/check.json; prints the flagged units. Homophones (素/速, 架/价) are not errors --
the score compares pinyin-free characters loosely, so read the flagged list rather than trusting a number.
"""
import argparse, concurrent.futures as cf, difflib, json, os, re, subprocess, tempfile

MODEL = os.path.expanduser("~/models/ggml-medium-q5_0.bin")
PROMPT = "以下是普通话旁白，使用简体中文。"


def norm(s):
    s = s.replace("RB三十四", "RB34").replace("RB-34", "RB34")
    return re.sub(r"[^\w]", "", s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("narration"); ap.add_argument("voice")
    ap.add_argument("--only")
    ap.add_argument("-j", type=int, default=3, help="clips checked at once (whisper takes ~1 GB each)")
    a = ap.parse_args()
    units = json.load(open(a.narration, encoding="utf-8"))["units"]
    want = set(a.only.split(",")) if a.only else None
    out_p = os.path.join(a.voice, "check.json")
    res = json.load(open(out_p, encoding="utf-8")) if os.path.exists(out_p) else {}
    with tempfile.TemporaryDirectory() as td:
        def check(u):
            if want and u["id"] not in want:
                return
            wav = os.path.join(a.voice, u["id"] + ".wav")
            if not os.path.exists(wav):
                return
            w16 = os.path.join(td, u["id"] + ".wav")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-ac", "1", "-ar", "16000", w16], check=True)
            hyp = subprocess.run(["whisper-cli", "-m", MODEL, "-l", "zh", "-np", "-nt", "--prompt", PROMPT, "-f", w16],
                                 capture_output=True, text=True).stdout.replace("\n", "").strip()
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav],
                                       capture_output=True, text=True).stdout)
            ref = norm(u["text"]); score = difflib.SequenceMatcher(None, ref, norm(hyp)).ratio()
            rate = len(ref) / max(dur, 0.1)
            flags = []
            if score < 0.85:
                flags.append("transcript differs")
            if rate < 2.6 or rate > 7.0:
                flags.append("rate %.1f chars/s" % rate)
            res[u["id"]] = {"text": u["text"], "heard": hyp, "score": round(score, 2), "dur": round(dur, 2), "flags": flags}
        with cf.ThreadPoolExecutor(a.j) as ex:
            list(ex.map(check, units))
    json.dump(res, open(out_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    bad = {k: v for k, v in res.items() if v["flags"]}
    print("%d checked, %d flagged" % (len(res), len(bad)))
    for k, v in sorted(bad.items()):
        print("%s %.2f %5.1fs %-22s %s\n      heard: %s" % (k, v["score"], v["dur"], ", ".join(v["flags"]), v["text"], v["heard"]))


if __name__ == "__main__":
    main()
