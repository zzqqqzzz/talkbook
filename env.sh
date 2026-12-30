# source env.sh  -- 在本目录里跑任何工具之前先执行；换了地址只改这里
_here="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
export PVE_DIR="${PVE_DIR:-$_here/vendor/pve}"                      # ComfyUI 客户端和 Qwen-Edit 工作流（gen_*.py 用）
export COMFY_HOST="${COMFY_HOST:-http://192.168.1.69:8188}"         # 4090
export FACTCHECK_BASE_URL="${FACTCHECK_BASE_URL:-http://192.168.1.51:8888/v1}"   # DeepSeek
export HISTOREDIA_STUDIO_HOST="${HISTOREDIA_STUDIO_HOST:-justinz@192.168.1.32}"  # 审片网站
export HISTOREDIA_KIWIX_BASE="${HISTOREDIA_KIWIX_BASE:-http://192.168.1.32:18089}"  # 离线维基百科
[ -d "$_here/.venv" ] && . "$_here/.venv/bin/activate"
