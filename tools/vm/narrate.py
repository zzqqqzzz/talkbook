# Talkbook narration on the shared 4090: Qwen3-TTS voice clone, ONE sentence per call.
# Before every sentence: if ComfyUI has work queued, release the GPU, wait until it has been idle for 3 minutes, reload.
# A CUDA OOM mid-sentence (ComfyUI started a job meanwhile) does the same and retries the sentence.
#   python narrate.py units.json ref.wav ref_text.txt outdir [--only u001,u007] [--take N]
import gc, json, os, sys, time, urllib.request, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
units = json.load(open(sys.argv[1]))["units"]; ref, ref_text, out = sys.argv[2], open(sys.argv[3]).read().strip(), sys.argv[4]
opt = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
only = set((opt("--only") or "").split(",")) - {""}; take = int(opt("--take", "0"))
os.makedirs(out, exist_ok=True)
def busy():
    try:
        q = json.load(urllib.request.urlopen("http://127.0.0.1:8188/queue", timeout=10))
        return len(q["queue_running"]) + len(q["queue_pending"])
    except Exception:
        return 0
def wait_idle(quiet=180):
    """block until ComfyUI's queue has been empty for `quiet` seconds in a row: a batch of back-to-back jobs
    leaves ~5 s gaps, and loading the TTS model into one of them takes the VRAM the next job needs (EP2)"""
    since = None
    while True:
        if busy():
            since = None
        elif since is None:
            since = time.time()
        elif time.time() - since >= quiet:
            return
        time.sleep(10)
model = prompt = None
def load():
    global model, prompt
    model = Qwen3TTSModel.from_pretrained(os.path.expanduser("~/tts/models/Qwen3-TTS-1.7B-Base"), device_map="cuda:0", dtype=torch.bfloat16)
    prompt = model.create_voice_clone_prompt(ref_audio=ref, ref_text=ref_text)
def unload():
    global model, prompt
    model = prompt = None; gc.collect(); torch.cuda.empty_cache()
done = 0
for u in units:
    if only and u["id"] not in only:
        continue
    dst = f"{out}/{u['id']}.wav"
    if os.path.exists(dst) and not only:
        continue
    for attempt in range(20):
        if busy():
            if model is not None:
                print("ComfyUI busy -> releasing GPU", flush=True); unload()
            wait_idle()
        try:
            if model is None:
                load()
            torch.manual_seed(1000 * take + int(u["id"][1:]))
            t = time.time()
            wavs, sr = model.generate_voice_clone(text=u["say"], language="Chinese", voice_clone_prompt=prompt)
            break
        except torch.OutOfMemoryError:
            # ComfyUI took the GPU in the middle of a sentence (EP2, u158): give it back, wait, retry this sentence
            print(u["id"], "CUDA OOM -> releasing GPU, retry", attempt + 1, flush=True); unload(); wait_idle()
    else:
        sys.exit("gave up on %s after 20 OOM retries" % u["id"])
    sf.write(dst, wavs[0], sr); done += 1
    print(u["id"], "%.1fs audio in %.1fs" % (len(wavs[0]) / sr, time.time() - t), flush=True)
print("done", done, "peak VRAM GB", round(torch.cuda.max_memory_allocated() / 1e9, 1))
