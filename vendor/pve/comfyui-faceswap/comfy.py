# -*- coding: utf-8 -*-
"""Minimal ComfyUI HTTP client: probe, upload, queue, poll, download."""
import json, os, sys, time, uuid, mimetypes, subprocess, urllib.request, urllib.error, urllib.parse

HOST = os.environ.get("COMFY_HOST", "http://192.168.1.69:8188")


# ---------------------------------------------------------------- local probe
def probe_video(path):
    """-> dict(fps, frames, width, height, duration, has_audio). Needs ffprobe on PATH.

    Returns fps=None if ffprobe is unavailable; callers then skip audio muxing
    (the trim window can only be computed from a known frame rate).
    """
    info = {"fps": None, "frames": None, "width": None, "height": None,
            "duration": None, "has_audio": False}
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-print_format", "json",
             "-show_streams", "-show_format", path],
            capture_output=True, text=True, timeout=60)
        if out.returncode != 0:
            return info
        d = json.loads(out.stdout)
    except (FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError):
        return info

    for s in d.get("streams", []):
        if s.get("codec_type") == "audio":
            info["has_audio"] = True
        elif s.get("codec_type") == "video" and info["fps"] is None:
            num, _, den = (s.get("avg_frame_rate") or "0/0").partition("/")
            try:
                if float(den):
                    info["fps"] = float(num) / float(den)
            except ValueError:
                pass
            info["width"], info["height"] = s.get("width"), s.get("height")
            if s.get("nb_frames"):
                try:
                    info["frames"] = int(s["nb_frames"])
                except ValueError:
                    pass
    try:
        info["duration"] = float(d.get("format", {}).get("duration"))
    except (TypeError, ValueError):
        pass
    if info["frames"] is None and info["fps"] and info["duration"]:
        info["frames"] = int(round(info["duration"] * info["fps"]))
    return info


# ---------------------------------------------------------------- server I/O
def upload(path, subfolder="api", host=None):
    """Upload a local image or video into ComfyUI's input dir.

    -> the reference string for LoadImage `image` / LoadVideo `file`.
    """
    host = host or HOST
    if not os.path.exists(path):
        raise SystemExit("no such file: %s" % path)
    name = os.path.basename(path)
    ct = mimetypes.guess_type(name)[0] or "application/octet-stream"
    b = uuid.uuid4().hex
    parts = []
    for k, v in (("subfolder", subfolder), ("overwrite", "true")):
        parts.append(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n'
                      % (b, k, v)).encode())
    parts.append(('--%s\r\nContent-Disposition: form-data; name="image"; filename="%s"\r\n'
                  'Content-Type: %s\r\n\r\n' % (b, name, ct)).encode())
    with open(path, "rb") as fh:
        parts.append(fh.read())
    parts.append(b"\r\n")
    parts.append(("--%s--\r\n" % b).encode())
    req = urllib.request.Request(
        host + "/upload/image", data=b"".join(parts),
        headers={"Content-Type": "multipart/form-data; boundary=%s" % b})
    r = json.load(urllib.request.urlopen(req, timeout=600))
    sub = r.get("subfolder") or ""
    return "%s/%s" % (sub, r["name"]) if sub else r["name"]


def download(item, dest, host=None):
    """Fetch a history output entry {filename, subfolder, type} to a local path."""
    host = host or HOST
    q = urllib.parse.urlencode({"filename": item["filename"],
                                "subfolder": item.get("subfolder", ""),
                                "type": item.get("type", "output")})
    d = os.path.dirname(os.path.abspath(dest))
    if d:
        os.makedirs(d, exist_ok=True)
    with urllib.request.urlopen(host + "/view?" + q, timeout=600) as r, open(dest, "wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
    return dest


# ---------------------------------------------------------------- run + poll
def run(wf, cid="cli", timeout=5400, quiet=False, host=None):
    """Queue a workflow and block until it finishes. -> history entry for the prompt."""
    host = host or HOST
    req = urllib.request.Request(
        host + "/prompt", data=json.dumps({"prompt": wf, "client_id": cid}).encode(),
        headers={"Content-Type": "application/json"})
    try:
        pid = json.load(urllib.request.urlopen(req, timeout=60))["prompt_id"]
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        print("SUBMIT FAILED %s" % e.code, file=sys.stderr)
        try:
            print(json.dumps(json.loads(body), indent=1)[:3000], file=sys.stderr)
        except ValueError:
            print(body[:3000], file=sys.stderr)
        raise SystemExit(1)

    if not quiet:
        print("queued %s" % pid, flush=True)
    t0 = time.time()
    while time.time() - t0 < timeout:
        time.sleep(5)
        h = json.load(urllib.request.urlopen("%s/history/%s" % (host, pid), timeout=30))
        if pid in h:
            st = h[pid]["status"]
            el = time.time() - t0
            if not quiet:
                print("\n%s in %.0fs" % (st.get("status_str"), el))
            if not st.get("completed"):
                for m in st.get("messages", []):
                    print(json.dumps(m)[:2000], file=sys.stderr)
                raise SystemExit(1)
            return h[pid]
        if not quiet:
            sys.stdout.write("\r  rendering... %3.0fs" % (time.time() - t0))
            sys.stdout.flush()
    raise SystemExit("timed out after %ss" % timeout)


def outputs(hist, kinds=("images", "video", "gifs")):
    """Flatten a history entry's output items."""
    got = []
    for _, out in (hist.get("outputs") or {}).items():
        for k in kinds:
            got.extend(out.get(k) or [])
    return got
