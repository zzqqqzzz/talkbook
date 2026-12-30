# 从这里开始（给新机器上的 agent）

本目录做**中文小说解说视频**。整理于 2026-12-30。用户用中文交流。

## 按顺序读
1. `CLAUDE.md`：协作约定和安全规则
2. `docs/NEW-MACHINE.md`：装环境，跑 `source env.sh && python3 tools/check_env.py`
3. `docs/HARDWARE.md`：DeepSeek、4090、审片网站等在哪、怎么用、什么不能碰
4. `docs/CHANNEL.md`：频道定位、版权、发布
5. `works/classic.md`：**下一部作品**，8 条选题，情节已对原文核过
6. `PROJECT.md`（通用规范）→ `tools/README.md`（出片流程和踩过的坑）→ `docs/LESSONS.md`（从 historedia 带来的经验）

做一集时用技能 `.claude/skills/make-novel-episode/SKILL.md`。

## 现状
| 作品 | 状态 |
|---|---|
| 阿西莫夫「基地宇宙」`works/foundation.md` | EP1–EP5 完成，用户已通过；EP6 初剪完成（`out/foundation/ep6-20261229.mp4`）。2026-12-30 整理时，旧机器上另一个会话正按审片意见改图，以 `docs/memory/talkbook-progress.md` 和用户的说法为准 |
| 古典奇案与志怪 `works/classic.md` | 只有选题和原文，**没写稿、没画图、没配音** |

## 要用户先定的事
- 频道名（候选见 `docs/CHANNEL.md`，都还没查重名）
- 旁白用用户本人的声音，还是沿用基地的合成女声
- 古典系列的画风（先出几张样张给用户选）
- 第 1 集做哪条（建议「沈小官一鸟害七命」）
- 《基地》六集怎么发布：原著仍受版权保护，见 `docs/CHANNEL.md`

## 目录里新增了什么
| 位置 | 内容 |
|---|---|
| `docs/` | 上面几份说明；`docs/memory/` 是旧机器上 Claude 记忆的副本（记忆不会跟着目录走） |
| `research/book-text/c01`–`c08` | 8 篇古典原文，来源见 `research/classic-sources.md` |
| `vendor/pve/` | 出图工具依赖的 ComfyUI 客户端和工作流，原来在本目录之外 |
| `vendor/historedia/` | 配乐、标签检查、离线维基查询、录音台源码、TTS 事故记录 |
| `tools/check_env.py`、`tools/factcheck_classic.py` | 环境检查；古典小说版事实核查 |
| `tools/vm/setup.sh`、`qwen_bake.py`、`bake.json`、`ref_text.txt` | 4090 上 TTS 的安装和选声音脚本副本 |
