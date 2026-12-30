# 出片流程（EP1 实测，2026-12）

EP1 已按这条线走通：14:15 成片，62 格，审片通过（「pretty good」）。EP2 起照此执行。
每一步的产物都推到 Historedia Studio 审：`python3 tools/publish.py foundation`
→ http://192.168.1.32:5300/film/talkbook-foundation（People / Keys / Film 页）。
Keys 和 Film 页都按集分 EP 标签；Film 页每集放 `out/<作品>/epN-<日期>.mp4` 里最新的一版（`ep1-voice-samples.mp4` 这类不带日期的不上）。

## 0. 机器与安全

- **TTS 绝不在本机跑**（含小测试），也绝不一次合成长音频：一句一调用，事后拼接。
  只在 4090 VM（`ssh justinz@192.168.1.69`）上跑，详见 `~/.claude/CLAUDE.md`。
- 4090 的 ComfyUI（:8188）是和 historedia 共用的：不要清它的队列、不要停它的任务。
  生图任务正常排队即可；TTS 必须经 `tools/vm/guard.sh`（队列空才开跑、先 `/free`、内存上限 16G）。
- VM 系统盘只有 62 GB：模型、venv、缓存一律放 `/data`（`~/tts` → `/data/tts`，`UV_CACHE_DIR=/data/tts/uv-cache`）。
- `research/book-text/` 是原著全文，只供本地核实，**永不发布**。

## 1. 稿子

`scripts/foundation-epN-*.md`：先骨架 → 确认 → 正文（见根目录 CLAUDE.md）。
正文里用 `〔N-xx〕` 标出每一格的起点；`（停两秒）`、`静一拍` 会被读成停顿；
§7 术语卡表（`| 名称 | N-xx | 文案 |`）和「首现英文」决定屏幕文字。EP1 稿是格式范本。

**机器核查（EP2 起）**：`python3 -I tools/factcheck.py <稿> <书号> --panels 2-03,2-08:2-18`
把整本书（带行号）和相关画格的旁白交给局域网 DeepSeek（`http://192.168.1.51:8888/v1`，1M 上下文，
书不出局域网），逐条判 supported / contradicted / unsupported，报告写到 `scripts/reviews/<稿>-factcheck-<书号>.md`。
每次 5–10 分钟。**一次只送 3–6 格**：格数太多推理会拉得很长；用 `--out` 给每块单独的报告名。推理长度由 `--budget` 封顶（默认 48000 token，见下）。判定只是线索：非 supported 的条目一律用 `tools/cite.py` 回读底本再决定改不改。
zsh 里别用 `set -- $var` 拼参数（不分词），把每本书的调用逐行写出来。

**写骨架前找位置（EP3 起）**：`python3 -I tools/outline.py <书号> --focus "要详答的问题" --out research/outlines/<书号>.md`
让 DeepSeek 读整本书，按章列出关键事件和行号，外加 `--focus` 问题的详答。一本 25–30 万字的书要 25–60 分钟；
默认 `--effort medium`、`--budget 32000`。
**推理封顶（2026-12-26 查明）**：以前"跑空"（262144 token 全是推理、一个字没答）不是额度用完，是请求没带上限，撞到服务端的 `default_output_tokens`。
服务端（tensorfold）认顶层字段 `thinking_budget`：推理到数就停，转去写答案（小请求实测：设 200，停在 201，正常作答；`thinking_token_budget` 无效）。
EP5 机审 13 块里有 3 块冲到 48000 上限，都照常给出了答案；其余各块只用 5000–14000。
两个脚本现在都带 `thinking_budget` 和 `max_tokens`；推理被截断时会打印一行 note，那份结果要多核对。
大纲只是线索，行号偶有偏差：写进稿子和 canon-facts 的每个行号都要逐行回读底本。`research/outlines/` 含书的内容，和 book-text 一样只在本地，不发布。
核查结果随 `publish.py` 上到 Studio 的 Keys 页（按集分页：EP1–EP6），每格下面列出各条判定。改完稿后把处理结果写进 `scripts/reviews/<稿>-factcheck-resolved.json`（`{"2-21": "v1.1 已改：……"}`，误报也写），页面就把该格的问题标成已处理。还没画的集，Keys 页按稿里的 `〔N-xx〕` 逐格列旁白，可以先逐格审稿。

## 2. 画格

1. 写 `panels/foundation/epN.json`（范本：`panels/foundation/build_ep1.py` 生成 ep1.json 的脚本）。
   每格：`id`、`refs`（角色表里的 `角色:造型`）、`scene`（英文画面描述）、可选 `desc`（覆盖该格的外貌/服装）、
   `checks`（`narration`、`count` 人/机器人数、`must`、`must_not`）。
2. `python3 tools/gen_panels.py foundation epN -j 4`：Z-Image Turbo 文生图，每格最多试 8 张，
   每张由 `check_panels.py`（claude haiku 看图）按清单判，第一张通过的进 `panels/foundation/epN/<id>.png`，
   记录在 `epN-checks.json`。
3. **自动验收之后还要人眼看一遍**（接触表），看出的问题要**加进该格的清单**再重画，让检查器以后能拦住。

画格的教训（都踩过）：
- 模型会画出 prompt 里提到的一切，哪怕写了 "no"：只描述画面里**有**的东西，别写比喻（"像关怀的手" → 画出了手）。
- 无人物的格：去掉风格里的人体描述（gen_panels 已自动做），并在清单里写 `humans:0` 和「不要出现人脸」——否则会凭空长出一张大脸。
- "police detective" 会画出带徽章的制服：便衣角色每格写 `desc`（civilian suit）。
- 群众不算人物、不计数。名字只是标签：按外貌判，不要求画面"证明"是谁。
- 一句旁白里画面要变 → 拆成 `N-xxa` / `N-xxb`，后一格的 `checks.narration` 从切换处的文字开始。
- 检查器会放过**重复的道具**（EP2 2-06b：脸上戴着一副、手里又掉下一副眼镜，判了通过）：画面写"他脸上没戴眼镜，一副眼镜在半空往下掉"，清单加一条「两副眼镜」。
- 背景会多长出一个人（2-48）：scene 里写 "Only three people … nobody else"，清单再加一条「还有第四个人」。
- 人物要"挺身上前"时，把她放在前景、写清动作朝向谁，否则会站在远处当背景（2-41）。
- **角色表里的措辞会带进每一格**，EP2 踩到的几个（都在 build_ep2.py 里按格或按集用 `desc` 覆盖）：
  法斯陀夫 "large ears" → 精灵尖耳；贝莱 "utilitarian city suit"、阿玛狄洛 "tailored Spacer coat" → 军装式肩章臂章（检查器多半放过）；
  阿玛狄洛 "hard smile" → 输了官司还在笑；吉斯卡 "glowing red eyes" → 死了眼睛还亮着。表情、眼睛状态和角色表冲突的格，`desc` 整段重写。
- 清单里写了画不出来、看不出来的外貌细节（"大耳朵""稀疏银发"）会让好图一直判不过：清单只写一眼能辨认的特征。
- 体型（2026-12-23）：场景里写 "big" 的角色会被画成胖子（EP4 哈定五格全胖）。原著"魁梧"要写成 tall, lean, broad-shouldered，清单加一条 must_not「画成圆脸、大肚子的胖子」。
- 星舰（2026-12-23）：太空船是 cast 里 `"ship": true` 的条目（设计讨论见 studio/ship-design/README.md），画格用 refs 引用；场景里只写 spacecraft / starship，不写 warship、battleship、cruiser、vessel——这些词会画出飘在天上的海军军舰。设定图用 `tools/gen_ships.py` 生成（gen_cast.py 跳过 ship）。
- 检查器判不过、但人工看过确实没问题的格：在 `epN-checks.json` 里把 status 改成 `manual`，`manual` 字段写理由，Keys 页显示「人工通过」。
- EP2 实测：60 格四轮（首轮 44 过；人工复看又退回 9 格）共约 2 小时。**每轮跑完都要看接触表**，自动验收通过的也会有错。
- EP2 起每集的画格规格由 `panels/foundation/build_epN.py` 生成（EP2 60 格，含 2-06b/c、2-18a/b、2-27a/b）。在 4090 上约 7 秒一张（含 haiku 判图）。

## 3. 旁白（声音 = C：Qwen3-TTS 设计女声）

1. `python3 tools/narration.py scripts/<稿>.md panels/foundation/epN.json -o studio/epN-narration.json`
   → 一句一个单元（停顿、对应画格、字幕、英文首现注释、RB-34 → RB三十四；两句原著引文只读不上字幕）。
   集号不写死（2026-12-21 改，EP1 重跑输出逐字节不变）：首现英文表从稿子 §7「### 首现英文」读，
   `（English，2-08 转入该作时括注）` 这类带格号的条目是不念的书名，挂在那一格的第一句字幕上；
   原文引用从稿头 `> 原文引用…「…」` 读，引文前的「…是这么写的：」处拆成单独一句，只念不上字幕；
   单独成行的「（停一拍）」「（静三秒…）」也算停顿。
2. 在 VM 上合成（脚本副本在 `tools/vm/`，VM 上在 `~/tts/`）：
   ```
   scp studio/epN-narration.json justinz@192.168.1.69:~/tts/
   ssh justinz@192.168.1.69 'cd ~/tts && nohup bash guard.sh ~/tts/qwen/bin/python narrate.py epN-narration.json \
       narrator_female.wav ref_text.txt /data/tts/epN > narrate-epN.log 2>&1 &'
   ```
   一句一调用；ComfyUI 来活时自动让出显卡、等队列空再继续。EP1 160 句约 45 分钟，显存峰值 4.9 GB。
   单句重录：加 `--only u088 --take 1`，输出到另一个目录。
   ⚠ EP2 实测：ComfyUI 有人连续出图时（约 20 秒一张、间隔仅 5 秒），"队列空就加载"会和下一张抢显存，
   两边都可能 OOM。现在 narrate.py 让出显卡后要等队列**连续空闲 3 分钟**才重载，句中 OOM 会让出并重试这一句；
   中途停下后用 `tools/vm/resume.sh`（同样等 3 分钟空闲再经 guard.sh 启动）续跑，已合成的句子自动跳过：
   `ssh … 'cd ~/tts && (setsid nohup bash resume.sh epN-narration.json narrator_female.wav ref_text.txt /data/tts/epN > narrate-epN.log 2>&1 < /dev/null &)'`
   停自己的进程用 PID（`ps -eo pid,cmd | grep "[n]arrate.py"` 再 `kill`）；别用 `pkill -f`，它会连同那条 ssh 命令一起匹配掉。
3. `rsync -a justinz@192.168.1.69:/data/tts/epN/ studio/voice/epN/`，
   `python3 tools/check_voice.py studio/epN-narration.json studio/voice/epN`（本机 whisper，只是语音识别）。
   被标出的多是同音字（小机/小鸡、厄比/恶笔、第零/地灵、锦/景，后者已人耳确认读音正确）和数字写法；whisper 听不出声调，多音字要人耳听。

## 4. 成片

```
../historedia-ai/video/.venv/bin/python tools/cut.py foundation epN --voice studio/voice/epN --only-timeline   # 先看时长
../historedia-ai/video/.venv/bin/python tools/cut.py foundation epN --voice studio/voice/epN --panels N-01   # 试一格
../historedia-ai/video/.venv/bin/python tools/cut.py foundation epN --voice studio/voice/epN                 # 全片（3 格并行）
../historedia-ai/video/.venv/bin/python tools/cut.py foundation epN --voice studio/voice/epN --panels N-01 --join   # 换了一格的图：只重渲染它，合成全片
```
→ `out/foundation/epN-<日期>.mp4` + `.srt`。加 `--tight` 收紧停顿（用户 2026-12-27 指出 EP4 停顿太多）：Qwen3-TTS 逐句合成，会在没有标点处停、把逗号冒号拉到 0.7–1 秒，剪辑又加句间 0.35 秒；`tighten()` 把静音对到标点上设上限，没标点的压到 0.09 秒，稿子写明的停拍不动。换格重剪时也要带 `--tight`，否则时间线不同。
Homebrew ffmpeg 没有 drawtext/libass，所有屏幕文字都是 Pillow 画的 PNG。
坐标字幕取 `works/foundation.md` 里以 `EPN` 开头的那一行（整行，含空格）；它和集名叠在稿子「## 2. 坐标字幕」那一节标的格上。
术语卡取稿子 §7 表格（格号可带字母）。
字幕换行不拆英文单词；括注（如「（《机器人与帝国》 Robots and Empire）」）放得下一行时整段挪到下一行。
抽帧检查时一张图一条 ffmpeg 命令（多输入共用一条命令会全抽成第一个文件）。

## 5. 给不在家的用户看

claude.ai 私有页面「EP1 成片 · 谁算「人类」」（`studio/voice-page/`）：单文件上限 32 MB，
所以 720p（crf 27）切成约 20 MB 的三段，页面里自动连播。

### EP3 lessons (2026-12-22)

- Splitting a panel into a/b after narration exists: rename the png and the checks-json key, change every reference to the old id (the §7 term-card table too, or cut.py fails with KeyError), then re-run narration.py so the spans pick up the new panels (the spoken text stays the same, so the clips stay valid).
- A cast appearance written as "short, smooth round face" draws a boy: give adults an age, "adult proportions" and "firm jaw", plus a must_not.
- Watch for misreadings in TTS: 区长年纪 (heard as 长年), 逮个正着 (zháo), 踉踉跄跄; reword in the script, or add a SAY override (园丁长→园丁掌).
- resume.sh waits for 3 idle minutes of ComfyUI: don't queue panels while a retake is waiting.

### Character LoRA pilot (2026-12-24, in progress)

Goal: a scene's people come from the cast sheet instead of text (text drifted, e.g. "big" drew a fat Hardin).
- Data: `tools/gen_lora_data.py` makes 16 Qwen-Image-Edit pictures per character from its sheet (`lora/<work>/<id>-<form>/`, captions `<token>, <shot>`; token = `<id><form>tb`, e.g. hardinyoungtb, mallowtb). Copy the folder to `/data/lora/data/` on the VM.
- Train: `tools/vm/lora/train.sh` (VM copy `/data/lora/train.sh`): `cd /data/lora && (setsid nohup bash train.sh <token> <data dir> 1500 man > train-<x>.log 2>&1 < /dev/null &)`. ai-toolkit (ostris) in /data/lora, Z-Image Turbo + training adapter, rank 16, about 2.7 s/step with DOP (about 70 min for 1500). The guard starts only when ComfyUI's queue is empty and frees its VRAM first. Output goes to `/data/lora/output/<token>/`; a rerun under the same token resumes, so move the old folder aside first.
- Local patches in the VM's ai-toolkit (commit 6eb28f0): `TEXT_EMBED_CACHE_BATCH = 2` (16 ran out of memory) and the device check in `z_image.py get_prompt_embeds` (cuda vs cuda:0 moved the quanto text encoder twice and failed with "Couldn't swap QLinear.weight").
- Use: copy to `/opt/ai/comfyui/models/loras/talkbook_<token>_<step>.safetensors`; in the Z-Image workflow put `LoraLoaderModelOnly` between UNETLoader and ModelSamplingAuraFlow (it works on the int8 convrot unet). Prompt: `<token>, <appearance text>`.
- Without DOP (first Hardin run): face and costume locked to the sheet, but at strength 1.0 the panel turned flat like the sheet, poses went stiff and the teal sash spread to the other men in the panel; 0.6–0.7 brought back poses and backgrounds, but the sash still spread. So train with a class word (DOP on).
- With DOP (class "man", 1500 steps, about 3.7 s/step, 92 min): composition, poses and background stay as without the LoRA; the face and costume follow the sheet (stand collar; no stray brown hair or epaulettes). The sash still spread to a warlord at strength 1.0 (one of four tries); at 0.8, or with the step-1000 file at 1.0, it did not. Use about 0.8.
- zsh does not split `S="ssh …"; $S cmd` into words: in background loops write ssh out in full.
- Watching the VM: `pgrep -f "[r]un.py …"` — without the bracket, pgrep matches its own ssh command line.

### EP5 画格的教训（2026-12-27）
- 不要写 clown / court entertainer：会画成白脸红鼻的马戏小丑。写衣服就够了（"faded orange tailcoat with purple patches"）。
- 大鼻子不要写 "juts out like a handle"：会画成匹诺曹。写 "large hooked aquiline nose"。
- "ruddy / pink cheeks / flushed red" 会画出红鼻头。
- 蓝绿色的行星总是画成地球；要别的星球就画低轨道俯瞰的弧形地平线。
- 做动作的角色容易既有动作又多画一个半身像：去掉这个角色的 ref，在 scene 里直接描述他。
- 自动检查放过了 5-56 重复的安索等错误：每一格都要人眼看过。

### 定型图当参考图出图（2026-12-27，用户规则）
- 规则：人物、反复出现的道具和场所先做定型图，再用 Qwen-Image-Edit 2509 以定型图为参考图画格；提示词不写长相衣着。`gen_panels.py` 对带 `imgs`+`edit` 的格走参考图；指令集中写在 `panels/<作品>/refs.py`，由 build_epN.py 套用。
- 时光穹窿：`assets/cast/vault/main_full.png`（空）、`seldon_full.png`（有谢顿）。以整张场所图作 image1，"Keep image 1 exactly the same … only add …"，房间最稳。
- 不带 Lightning、20 步、cfg 2.5，每张约 50 秒。人物参考图最多 3 张；加头像能稳住脸（只给全身像时谢顿长出过胡子）。
- 参考图的表情会粘住：要换表情，提示词得明说 "his expression has changed"。两人有肢体互动的格（5-07）容易错脸、错拿枪，要多抽或分步画：先裁掉旧图白边存成 `comp/<ep>/<格>b.png`（写 `comp:b`），已经对的人不动，一次只改一个人或只换背景。
- 场所图里一次加两个人常会串脸串衣服；检查器看不出（5-01、5-02、5-17 都判过），必须人眼对照定型图。同一场戏的格要用同一张底图（人数、座位、衣服都要连得上；EP4 4-01/02/03/11 曾因各用空场图丢了五位老人），先定第一格，后面的格以它为 `comp:b`。改不掉串脸时分两步：先把那个人擦掉，再按定型图加进去（5-33b）。旧图带边框，出来也带边框。
- 城市与街道（用户 2026-12-28 指出 EP5 5-05）：核能时代的未来城市，不能有电线杆、烟囱、老式汽车和路灯。端点星用定型图 `terminus`。只换背景时，最稳的是单图 `comp:x` + 文字写明「把旧房子换成什么」；多给一张城市参考图，人物容易丢或变样。`gen_panels.py` 会跳过已存在的候选编号，重画要换 `--seed`，否则看到的是旧图。

### EP6 画格的教训（2026-12-29）
- 一次加两个新人物常会互换衣服或脸（6-26、6-30、6-69）：每一步只加一个人，中间图放 `studio/baseline/comp/ep6/`，再以它为底加下一个。
- 自动检查放过了明显的错（6-05 布拉诺成了巨人、6-20 盖娅画成地球、6-38 飞船没换）：候选图全部要人眼看。人眼选定的写在 `panels/foundation/pick_ep6.py`，最后一轮之后跑一次。
- 几何图形（五十个点的球、月牙、圆盘）用 `draw_ep6.py` 直接画；局部小错（耳后突起、多余手印、视线方向）用 `comp_ep6.py` 修，比反复重抽快。
- 提示词写"哭、流泪"会把脸画成卡通：写 sad / frightened，或让人物背身。"silky hair" 会画成长发。
- 行星全景总会画成地球：写低轨道的弧形地平线。
- 规格里 `reuse` 的格直接复制成品（旧画或程序画的图），不出图。

## 6. 审片

`../historedia-ai/video/.venv/bin/python tools/video_review.py foundation all`（六集约一小时多），再加 `--series` 看跨集（约 12 分钟）。DeepSeek 看成片截图＋旁白＋定型图，不能听声音。意见约一半以上是误报或小事，每条都要对图、对原著核实。
