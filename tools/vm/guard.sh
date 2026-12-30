# run a TTS job on the shared 4090 only when ComfyUI is idle, with ComfyUI's cache freed and a hard RAM cap
set -e
q=$(curl -s -m 10 http://127.0.0.1:8188/queue | python3 -c "import json,sys;q=json.load(sys.stdin);print(len(q['queue_running'])+len(q['queue_pending']))")
[ "$q" = "0" ] || { echo "ComfyUI busy ($q jobs) -- not starting"; exit 3; }
curl -s -m 30 -X POST http://127.0.0.1:8188/free -H 'Content-Type: application/json' -d '{"unload_models":true,"free_memory":true}' >/dev/null; sleep 5
free_mb=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)
echo "GPU free ${free_mb} MiB"; [ "$free_mb" -gt 9000 ] || { echo "not enough free VRAM -- not starting"; exit 4; }
free -g | head -2
exec sudo systemd-run --scope --quiet -p MemoryMax=16G -p MemorySwapMax=0 --uid=$(id -u) --gid=$(id -g) --setenv=HOME=$HOME "$@"
