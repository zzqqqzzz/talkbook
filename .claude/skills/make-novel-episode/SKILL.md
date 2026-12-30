---
name: make-novel-episode
description: 制作一集中文小说解说视频（古典奇案与志怪，或已有作品的续集）：选题、骨架、正文、对原文核查、定型图、画格、旁白、剪辑、审片。用户说「做第 N 集」「写某篇的稿子」「继续做小说解说」时使用。不上传视频。
---

# 做一集小说解说

先读 `CLAUDE.md`、`works/<作品>.md`、`tools/README.md`。命令细节都在 `tools/README.md`，这里只列顺序和关口。
每次开工先 `source env.sh && python3 tools/check_env.py`。文件名：`scripts/<作品>-epN-<英文短名>.md`。

1. **读原文**：通读 `research/book-text/<书号>`，用 `tools/cite.py` 记行号，写进 `research/canon-facts.md`。
2. **骨架**：段落、字数配额、时间码、钩子、反转、每格一句画面。→ **停，请用户确认**
3. **正文**：格式照 `scripts/foundation-ep1-who-is-human.md`（`〔N-xx〕` 标画格，§7 术语卡和 `### 首现英文`）。
4. **核查**：古典用 `tools/factcheck_classic.py`，《基地》用 `tools/factcheck.py`，每次 3–6 格。非 supported 的逐条回读原文再决定改不改，处理结果写进 `scripts/reviews/<稿>-factcheck-resolved.json`。
5. **定型图**：角色表 → 人物、反复出现的道具和场所。→ **停，推到审片网站请用户确认**
6. **画格**：`panels/<作品>/build_epN.py` 生成规格 → `gen_panels.py`。自动判过的也要逐张看。
7. **旁白**：`narration.py` 切成一句一个单元。用户本人录音就按单元录；合成的话 → **停，先得到用户同意**，再到 4090 上经 `guard.sh` 跑，一句一次调用。之后 `check_voice.py`，重录有问题的句子。
8. **剪辑**：先 `cut.py --only-timeline` 看时长，再带 `--tight` 出全片。需要的话加轻底乐（`docs/LESSONS.md`）。
9. **自查**：抽帧看字幕和画面；`video_review.py` 的意见逐条核对。
10. **交片**：`publish.py` 推到审片网站，给用户链接。通过后写标题、简介（原著出处、AI 声明、音乐署名）、标签（低于 450 字符），备份到 NAS。
11. **记录**：新踩的坑写进 `tools/README.md`，进度写进 `START-HERE.md` 的「现状」。

不做：在用户的 Mac 上跑 TTS；一次合成长音频；清空或中断共用的 ComfyUI 队列；上传 YouTube；发布 `research/book-text/`。
