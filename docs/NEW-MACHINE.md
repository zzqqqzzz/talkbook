# 新机器准备

## 1. 拷贝
整个目录约 12 GB，其中 `studio/panel-candidates`（3.3 GB 候选图）和 `studio/cut`（4.7 GB 剪辑中间件）可以不带。
在旧机器上等别的会话停下后运行（目标换成新机器）：
```
rsync -a --exclude studio/panel-candidates --exclude studio/cut --exclude studio/.check-cache \
  /Volumes/work/workspace/talkbook/ 用户@新机器:~/talkbook/
```
只做古典系列的话，还可以加 `--exclude out --exclude lora --exclude studio/voice --exclude studio/baseline`。
之后只在一台机器上改；2026-12-30 起有 git 仓库（GitHub `zzqqqzzz/talkbook`，公开），只放文字和代码；图片、视频、音频在 NAS，其余没进库的见 `.gitignore`，换机器仍要拷整个目录。没进库的有 `works/*.epub`、
`research/book-text/`、`research/outlines/`（有受版权保护的全文）和 `out/`、`studio/`。

## 2. 安装
Mac：
```
brew install ffmpeg whisper-cpp rsync
cd ~/talkbook && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
mkdir -p ~/models && curl -L -o ~/models/ggml-medium-q5_0.bin \
  https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-medium-q5_0.bin
```
还需要 Claude Code 命令行 `claude`，已登录：`check_panels.py` 和 `cast_quotes.py` 用它的 haiku 看图、挑引文。
不能用 Claude 时加 `--llm <OpenAI 兼容地址>`；DeepSeek 能看图，但**没试过拿它当判图员**，先用几张已知结果的图校准。

## 3. ssh 钥匙
新机器要能免密登录 .69 和 .32：
```
ssh-keygen -t ed25519            # 已有就跳过
ssh-copy-id justinz@192.168.1.69
ssh-copy-id justinz@192.168.1.32
```
要是只允许钥匙登录，就在旧机器上把新机器的公钥加进对方的 `~/.ssh/authorized_keys`。这一步请用户来做。

## 4. 检查
```
source env.sh && python3 tools/check_env.py
```
只读，不启动任何东西。旧机器上全部通过。

## 5. 换机器会出问题的地方
- **字体路径写死成 macOS 的**：`tools/cut.py` 的 `FONT`、`tools/video_review.py` 的 `FONT`。Linux / Windows 换成 Noto Sans CJK 之类。
- **`panels/foundation/` 里的脚本写死了** `/Volumes/work/workspace/talkbook/`：只有重做《基地》时才要改；新作品别照抄这行。
- 文档里的 `../historedia-ai/video/.venv/bin/python` 一律换成本目录的 `.venv/bin/python`。
- 出图工具默认去 `../pve` 找客户端，`env.sh` 已改指 `vendor/pve`。所以**每次先 `source env.sh`**。
- 旧机器的 `~/.claude/CLAUDE.md` 和 Claude 记忆不会跟来：规则已写进本目录 `CLAUDE.md`，记忆副本在 `docs/memory/`。
