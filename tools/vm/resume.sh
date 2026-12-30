#!/bin/bash
# start narrate.py through guard.sh once ComfyUI has been idle for 3 minutes in a row (shared GPU, see narrate.py)
#   setsid nohup bash resume.sh <narrate.py args...> > log 2>&1 < /dev/null &
cd ~/tts
n=0
while [ $n -lt 18 ]; do
  q=$(curl -s -m 10 http://127.0.0.1:8188/queue | python3 -c "import json,sys;q=json.load(sys.stdin);print(len(q['queue_running'])+len(q['queue_pending']))")
  if [ "$q" = "0" ]; then n=$((n+1)); else n=0; fi
  sleep 10
done
exec bash guard.sh ~/tts/qwen/bin/python narrate.py "$@"
