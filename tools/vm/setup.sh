set -x
export PATH=$HOME/.local/bin:$PATH
command -v uv || (curl -LsSf https://astral.sh/uv/install.sh | sh)
export PATH=$HOME/.local/bin:$PATH
sudo apt-get install -y -q sox libsox-dev >/dev/null
# Qwen3-TTS
cd ~/tts && uv venv -p 3.12 qwen && VIRTUAL_ENV=~/tts/qwen uv pip install -q -U qwen-tts soundfile "huggingface_hub[cli]"
~/tts/qwen/bin/hf download Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign --local-dir ~/tts/models/Qwen3-TTS-1.7B-VoiceDesign
~/tts/qwen/bin/hf download Qwen/Qwen3-TTS-12Hz-1.7B-Base --local-dir ~/tts/models/Qwen3-TTS-1.7B-Base
echo QWEN_DONE
# CosyVoice 3
cd ~/tts && [ -d CosyVoice ] || git clone -q --recursive https://github.com/FunAudioLLM/CosyVoice.git
cd ~/tts && uv venv -p 3.10 cosy && cd CosyVoice && VIRTUAL_ENV=~/tts/cosy uv pip install -q -r requirements.txt
~/tts/qwen/bin/hf download FunAudioLLM/Fun-CosyVoice3-0.5B-2512 --local-dir ~/tts/models/Fun-CosyVoice3-0.5B
echo COSY_DONE
df -h / | tail -1
