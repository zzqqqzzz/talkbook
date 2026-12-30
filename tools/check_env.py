#!/usr/bin/env python3
"""New machine check: is everything the pipeline needs here and reachable? Read-only, starts nothing.

    source env.sh && python3 tools/check_env.py
"""
import concurrent.futures as cf, importlib.util, json, os, shutil, subprocess, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env = os.environ.get
COMFY = env("COMFY_HOST", "http://192.168.1.69:8188")
LLM = env("FACTCHECK_BASE_URL", "http://192.168.1.51:8888/v1")
STUDIO = env("HISTOREDIA_STUDIO_HOST", "justinz@192.168.1.32")
KIWIX = env("HISTOREDIA_KIWIX_BASE", "http://192.168.1.32:18089")


def get(url):
    return urllib.request.urlopen(url, timeout=8).read()


def queue():
    q = json.loads(get(COMFY + "/queue"))
    return "排队 %d，在跑 %d" % (len(q["queue_pending"]), len(q["queue_running"]))


def ssh(host, cmd="echo ok"):
    r = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8", host, cmd], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError((r.stderr.strip() or "exit %d" % r.returncode)[-120:])
    return r.stdout.strip().replace("\n", " | ")


def program(name):
    if not shutil.which(name):
        raise RuntimeError("没装")
    return shutil.which(name)


def module(name):
    if not importlib.util.find_spec(name):
        raise RuntimeError("没装：pip install -r requirements.txt")
    return "ok"


def path(p):
    p = os.path.expanduser(p)
    if not os.path.exists(p):
        raise RuntimeError("没有 " + p)
    return p


def pve():
    d = env("PVE_DIR") or os.path.join(ROOT, "..", "pve")
    path(os.path.join(d, "comfyui-faceswap", "comfy.py"))
    return path(os.path.join(d, "comfyui-story", "wf_story.py"))


CHECKS = [
    ("必需", "ffmpeg", lambda: program("ffmpeg")), ("必需", "ffprobe", lambda: program("ffprobe")),
    ("必需", "rsync", lambda: program("rsync")), ("必需", "ssh", lambda: program("ssh")),
    ("必需", "Python 包 numpy", lambda: module("numpy")), ("必需", "Python 包 Pillow", lambda: module("PIL")),
    ("必需", "Python 包 soundfile", lambda: module("soundfile")),
    ("必需", "ComfyUI 客户端 PVE_DIR", pve),
    ("必需", "字体（cut.py）", lambda: path("/System/Library/Fonts/Hiragino Sans GB.ttc")),
    ("必需", "字体（video_review.py）", lambda: path("/System/Library/Fonts/STHeiti Medium.ttc")),
    ("必需", "claude 命令（判图）", lambda: program("claude")),
    ("必需", "whisper-cli（回听）", lambda: program("whisper-cli")),
    ("必需", "whisper 模型", lambda: path("~/models/ggml-medium-q5_0.bin")),
    ("必需", "DeepSeek", lambda: json.loads(get(LLM + "/models"))["data"][0]["id"]),
    ("必需", "4090 ComfyUI", queue),
    ("必需", "4090 ssh + TTS", lambda: ssh("justinz@192.168.1.69", "ls -d /data/tts/qwen/bin/python /data/tts/narrator_female.wav; df -h /data | tail -1")),
    ("可选", "审片网站 ssh", lambda: ssh(STUDIO)), ("可选", "离线维基百科", lambda: "ok" if get(KIWIX + "/") else ""),
]


def run(c):
    try:
        return True, str(c[2]())
    except Exception as e:
        return False, "%s: %s" % (type(e).__name__, e)


with cf.ThreadPoolExecutor(8) as ex:
    results = list(ex.map(run, CHECKS))
bad = 0
for (need, name, _), (ok, note) in zip(CHECKS, results):
    bad += (not ok and need == "必需")
    print("%s  [%s] %-24s %s" % ("✓" if ok else "✗", need, name, note))
print("\n%s" % ("可以开工" if not bad else "%d 个必需项没通过，见 docs/NEW-MACHINE.md" % bad))
raise SystemExit(1 if bad else 0)
