# Qwen3-TTS bake-off: design two narrator voices from text, then clone each, one sentence per call.
import json, os, sys, time, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
cfg = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
M = os.path.expanduser("~/tts/models/")
def load(name):
    return Qwen3TTSModel.from_pretrained(M + name, device_map="cuda:0", dtype=torch.bfloat16)
vd = load("Qwen3-TTS-1.7B-VoiceDesign")
print("languages", vd.get_supported_languages(), flush=True)
for v in cfg["voices"]:
    t = time.time()
    wavs, sr = vd.generate_voice_design(text=cfg["ref_text"], instruct=v["instruct"], language="Chinese")
    sf.write(f"{out}/ref_{v['id']}.wav", wavs[0], sr); print("ref", v["id"], round(time.time() - t, 1), "s", flush=True)
del vd; torch.cuda.empty_cache()
base = load("Qwen3-TTS-1.7B-Base")
for v in cfg["voices"]:
    prompt = base.create_voice_clone_prompt(ref_audio=f"{out}/ref_{v['id']}.wav", ref_text=cfg["ref_text"])
    for s in cfg["sentences"]:                      # one sentence per call -- never a paragraph
        t = time.time()
        wavs, sr = base.generate_voice_clone(text=s["t"], language="Chinese", voice_clone_prompt=prompt)
        sf.write(f"{out}/qwen_{v['id']}_{s['id']}.wav", wavs[0], sr)
        print("qwen", v["id"], s["id"], round(time.time() - t, 1), "s", flush=True)
print("peak VRAM GB", round(torch.cuda.max_memory_allocated() / 1e9, 1))
