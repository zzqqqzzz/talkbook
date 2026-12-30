#!/usr/bin/env python3
# Builds panels/foundation/ep4.json: all EP4 panels in script order (scripts/foundation-ep4-millennium-crisis.md, §8 picture table).
# Same conventions as build_ep3.py: describe only what is in the picture (no metaphors, no "no X"), at most two named
# characters in the foreground, the checklist in Chinese, counts only for figures that are not a crowd.
# No robots, no Daniel (works §1, §6). No readable text anywhere: the KSP tattoo is a glowing smudge, the Empire emblem
# is a golden sun with a slanted starship (no letters), newspapers and letters are blank.
import json, re

ROOT = "/Volumes/work/workspace/talkbook/"
ep1 = {p["id"]: p for p in json.load(open(ROOT + "panels/foundation/ep1.json", encoding="utf-8"))["panels"]}
COMMON = ep1["1-18"]["checks"]["must_not"][:4]
NO_FACE = "画面前景有大的人物、人脸或半身像（这一格不该有具体人物）"
NO_ROBOT = "画面里出现机器人或金属人"
NO_LETTERS = "画面里有可读的文字或字母（徽章图案本身可以有）"
DUP = "同一个具名人物在画面里出现两次（例如一个在前景、一个在远处）"
NO_BLOOD = "画面里有血或尸体"
NO_BUBBLE = "画面里有对话气泡"
CROSS = "衣服上有十字架图案"

# --- narration per marker, from the script ---
txt = open(ROOT + "scripts/foundation-ep4-millennium-crisis.md", encoding="utf-8").read().split("## 7.")[0]
txt = re.sub(r"^>.*$", "", txt, flags=re.M)
txt = re.sub(r"（[^）]*）", "", txt).replace("**", "")
parts = re.split(r"〔(4-\d+[a-z]?)〕", txt)
NAR = {}
for i in range(1, len(parts), 2):
    body = re.sub(r"^#.*$|^---$", "", parts[i + 1], flags=re.M)
    NAR[parts[i]] = re.sub(r"\s+", "", body)


def cut(pid, a, b=None):
    s = NAR[pid]
    i = s.index(a) if a else 0
    j = s.index(b) if b else len(s)
    return s[i:j]


# --- looks (checklist wording: only what one glance can tell) ---
HARDIN_Y = "哈定：三十多岁、高个子、肩膀宽、身材精干（不胖）的年轻男人，深色短发，奶油色外套配青绿色绶带"
HARDIN_FAT = "哈定画成了圆脸、大肚子的胖子"
HARDIN_O = "哈定：六十多岁、高个子、肩膀宽、身材精干（不胖）的男人，头发花白稀疏，奶油色外套配青绿色绶带"
SELDON_O = "坐在轮椅上的白发老人"
MALLOW = "马洛：四十多岁、高大魁梧的男人，深色短发，赭色和棕色的商人外套"
RIOSE = "里欧思：年轻的将军，方下巴，深色短发，深红配金色的军装"
BARR = "巴尔：留白色短胡子的老人，深蓝色旧外套"
DEVERS = "迪伐斯：高个子，修剪整齐的深色络腮胡，短皮夹克"
BRODRIG = "布洛缀克：瘦削优雅的朝臣，浅灰配银色的高领礼服"
CLEON2 = "克里昂二世：满脸皱纹的老皇帝，紫金色长袍，半躺在大床上"
WIENIS = "温尼斯：皮肤黝黑的中年男人，鹰钩鼻，头发灰白，暗红和黑色的宫廷长袍"
LEPOLD = "列普德：十五岁左右的少年国王，金白色加冕袍"
APORAT = "一个穿深红色法衣的年老教士"
SUTT = "瑟特：五十多岁的瘦削男人，灰色短八字胡，深灰色制服"
TWER = "杜尔：五十多岁、圆脸的男人，棕色外套"
ARGO = "阿斯培：秃顶的老人，后脑一撮灰发垂到肩上，花哨的礼服外套"
ONUM = "欧南·巴尔：白色长发的老人，褪色的深蓝外套"
DORWIN = "道尔文：长鬈发、金色蓬松鬓须的大臣，华丽的锦缎礼服"
RODRIC = "若缀克：穿深绿色军礼服、留短八字胡的使节"
FORELL = "弗瑞尔：五十多岁、身材粗壮的富商，叼着粗雪茄，深色西装"
PRIEST = "一个穿红色斗篷法衣、太阳穴有擦伤的男人"

PRIEST_DESC = ("a dazed middle-aged man in a brand-new, gaudy bright red cloak with plain gold trim and no symbols on it, a raw scrape on one temple, "
               "hands raised in a pleading gesture")
TIMELINE = ("A very long glowing horizontal timeline bar stretching across a starry deep-space background, with evenly spaced "
            "plain tick marks receding toward the right; a single small bright marker sits at the very far right end of the bar")
VAULT = ("A bare stone vault chamber: rows of plain chairs face a large empty glass cubicle that fills half of the room, "
         "lit by a soft dim amber light")
EMBLEM = "a golden sun with rays, with a slanted cigar-shaped starship laid across it"
# Spacecraft are cast entries (assets/foundation-cast.json, "ship": true; design talk in studio/ship-design/): ref them,
# and never call them warship / battleship / cruiser / vessel in a scene -- those words drew sea warships in the sky.
CRUISER = "奶油色的雪茄形长星舰（带赭金色或锈红色环带）"
TRADER = "赭黄色横长胶囊形、下半截深青色、锈红色大货门的小飞船"
TRANSPORT = "中间一条桁架、四周挂着球形舱的运输船"
SEA = "飞船像海上的船（有平甲板、烟囱、桅杆、水线），或像飞机（有机翼、尾翼）"
OLD_CRUISER = ("an immensely long, slender imperial starship six times longer than wide, shaped as a faceted cylindrical spindle tapering symmetrically to blunt tips at both ends, its whole hull a closed armoured shell, the top as smooth and bare as the underside, pierced only by rows of tiny dark ports, encircled around its forward third by two thick raised ochre-gold armour rings, its plating painted in its own fleet's colour, patched and worn, its sides plain, and a recessed teal-glowing rear drive ring")


HY, HO, SO = "hardin:young", "hardin:old", "seldon:old"


def P(pid, refs, scene, must, count=None, should=None, extra_not=None, narration=None, desc=None, no_text=None):
    ck = {"narration": narration if narration is not None else NAR[pid]}
    if count:
        ck["count"] = {k: v for k, v in zip(("humans", "robots"), count) if v is not None}
    ck["must"] = must
    if should:
        ck["should"] = should
    mn = list(COMMON)
    if no_text:
        mn[2] = no_text
    ck["must_not"] = mn + [NO_ROBOT] + (extra_not or [])
    if HY in refs or HO in refs:   # "big" / 魁梧 drew Hardin as a fat man in every panel (user, 2026-12-23)
        ck["must_not"].append(HARDIN_FAT)
    p = {"id": pid, "refs": refs, "scene": scene, "checks": ck}
    if desc:
        p["desc"] = dict(desc)
    return p


panels = [
 # ---- cold open
 P("4-01", [], VAULT + ". The glass cubicle is completely empty, nobody inside it. Five old white-haired scholars in long dark academic robes sit close together in the front row, tense, staring at the empty glass cubicle; "
   "far away from them, at the very end of the last row, one small seated figure of a young man in a cream coat lounges alone. Many chairs stand empty. Exactly six people.",
   ["石室里一排排椅子，大多空着", "几个穿深色长袍的白发老人坐在一起", "正前方一个空的大玻璃室"], should=["远处单独坐着一个穿奶油色外套的年轻人"], extra_not=["玻璃室里面有人", "前景有一个大的人物"], no_text=NO_LETTERS),
 P("4-02", [SO], "Inside a large glass cubicle in a dim stone vault, glowing faintly, an old man sits in a plain wheelchair with a closed book on his knees, "
   "smiling slightly as if about to speak. The light around the cubicle has dimmed to amber. Exactly one person.",
   [SELDON_O + "，在玻璃室里", "膝上放着一本书", "四周光线昏黄"], (1, 0)),
 P("4-03", [], "In a dim stone vault, five old white-haired scholars in long dark academic robes recoil in shock in their chairs, mouths open, eyes wide; one half rises from his seat, another clutches the arm of his chair. Soft amber light falls on them from the side. Exactly five people.",
   ["几个穿深色长袍的白发老人", "一脸震惊（张嘴、瞪眼）"], (5, 0), extra_not=[DUP], no_text=NO_LETTERS),
 P("4-04", [], TIMELINE + ".",
   ["一条横贯画面的刻度轴（等距的刻度线）", "发光的游标在最右端"], (0, 0), extra_not=["刻度上有数字", NO_FACE]),
 # ---- part 1: Hardin
 P("4-05", [SO], "A vast, dim imperial courtroom with towering dark columns and a high judges' bench far above. In the foreground, seen from behind and the side, a single old white-haired man in a long dark blue robe "
   "sits in a wheelchair facing the bench. Rows of officials watch from the shadows. Only one wheelchair in the whole picture.",
   ["宏大昏暗的帝国法庭，高高的审判席", "一个坐轮椅的白发老人"], extra_not=[DUP, "画面里有两个坐轮椅的人"]),
 P("4-06", [], "A single full-frame view of deep space at the very edge of the galaxy: a small lonely round planet seen whole as a sphere, with one tiny city glittering on its night side, and beyond it nothing but sparse stars and darkness; "
   "far off, a larger planet glows red.",
   ["太空里一颗孤零零的行星（球体），夜面有一小片城市灯光", "远处一颗发红光的行星"], (0, 0), extra_not=[NO_FACE, "画面被分成上下或左右几格"]),
 P("4-07", ["rodric"], "A plain spaceport hall on a small planet. A stiff, self-important envoy in a dark green military dress uniform with a sword at his hip strides in, "
   "chin raised; behind him, three soldiers in the same green uniforms with rifles.",
   [RODRIC + "，昂首走进来", "身后跟着几名穿绿军装的士兵"]),
 P("4-08", [HY, "rodric"], "A plain office. The tall, lean, broad-shouldered young mayor in a cream coat with a teal sash sits back casually, asking a question; across the desk the envoy in green dress uniform "
   "stares at him, eyes wide, completely taken aback. Exactly two people.",
   [HARDIN_Y + "，悠闲地坐着", RODRIC + "，一脸惊愕"], (2, 0), no_text=NO_LETTERS),
 P("4-09", ["dorwin"], "An ornate guest room. A foppish imperial chancellor with long elaborately curled hair and fluffy golden side-whiskers lounges in an armchair, "
   "gesturing elegantly with a lace handkerchief, chattering; on a small side table near him sits a small boxy recording device with a tiny red light. Exactly one person.",
   [DORWIN + "，挥着手帕谈笑", "旁边的小桌上有一台小录音机"], (1, 0)),
 P("4-10", [], "A long council table in a plain wood-panelled room. Five white-haired, white-bearded old scholars in long dark academic robes sit around it with folded hands, calm and smug. Exactly five people.",
   ["长桌边坐着几个穿深色长袍的老人", "神情平静"]),
 P("4-11", [SO], "Close view of a glass cubicle in a dim vault: inside it, the old man in the wheelchair leans forward slightly, one hand raised in explanation, speaking gravely. Exactly one person.",
   [SELDON_O + "，在玻璃室里抬手说话"], (1, 0)),
 P("4-12", [], "Night. The steps of a modest city hall building lit by lamps. Several young men in plain civilian clothes with hand weapons stand guard at the doors, alert. The windows are bright.",
   ["夜里，市政厅门口", "几个拿着武器的年轻人守住大门"], extra_not=["他们穿着军装或戴头盔"]),
 P("4-13a", [HY], "A barbarian king's throne room with rough stone walls and furs. The tall, lean, broad-shouldered young mayor in a cream coat with a teal sash stands before a bearded king on a heavy throne, "
   "speaking earnestly with one hand raised; the king listens, frowning. Exactly two people.",
   [HARDIN_Y + "，对着国王说话", "一个留胡子的国王坐在粗犷的王座上听"], (2, 0),
   narration=cut("4-13", None, "登陆一个月后")),
 P("4-13b", ["cruiser", "transport"], "Black space above a small planet: three separate groups of old cigar-shaped spacecraft close in from three sides, each group's hulls painted a different colour, blue, green and yellow; "
   "between them, a few transport spacecraft turn away from the planet and leave.",
   ["好几艘不同颜色（蓝、绿、黄）的雪茄形星舰"], (0, 0), should=["一颗行星", "有飞船调头离开"], extra_not=[NO_FACE, SEA], no_text=NO_LETTERS,
   desc={"cruiser": OLD_CRUISER}, narration=cut("4-13", "登陆一个月后")),
 P("4-14", [], "A temple-like power plant: a great glowing machine in a vaulted hall with incense smoke; priests in long crimson robes chant and move levers in a ritual, "
   "following a sacred procedure, one of them swinging a censer.",
   ["像神殿一样的大厅里，一台发光的大机器", "几个穿深红长袍的教士围着机器举行仪式"], extra_not=[CROSS]),
 P("4-15", ["cruiser"], "Black space above a planet: an enormous, ancient imperial starship, two miles long, hangs in orbit inside a ring of open orbital scaffolding, while tiny work craft and welding sparks swarm over its hull. "
   "Its cream plating is faded and streaked with rust, the golden sun emblem on its side half worn away.",
   [CRUISER + "，又旧又锈", "周围有太空脚手架或焊接的火花，正在修复"], (0, 0), extra_not=[NO_FACE, SEA], no_text=NO_LETTERS),
 P("4-16", ["wienis", HO], "A rich palace study at night. A swarthy middle-aged regent with a hooked nose and greying black hair, in dark red and black court robes, stands gloating over a seated man; "
   "the tall, lean, broad-shouldered older mayor with thinning grey hair in a cream coat with a teal sash sits relaxed in an armchair, a glass in his hand, unbothered. Exactly two people.",
   [WIENIS + "，站着，得意", HARDIN_O + "，坐着，手里一杯酒，从容"], (2, 0)),
 P("4-17", ["lepold"], "A grand palace throne hall plunged into darkness: a heavy jewelled throne lies toppled over on its side on the floor beneath a tall window, and a slim teenage king in a gold and white coronation robe "
   "sits sprawled beside it, terrified. Courtiers in the shadows. Through the window the whole city lies dark, except one distant temple glowing brightly.",
   [LEPOLD + "，瘫坐在地上", "大厅很暗", "窗外远处一座神殿发亮"], should=["王座翻倒在地", "窗外城市其余地方是黑的"], no_text=NO_LETTERS),
 P("4-18a", ["aporat"], "The command communications room of a huge warship. An austere elderly priest in deep crimson vestments raises both arms high, pronouncing a curse; "
   "his image is repeated on many glowing screens along the wall. The ceiling lights are dying out. Two officers behind him stare in fear.",
   [APORAT + "，高举双手", "墙上许多屏幕都是他的影像"], should=["灯光昏暗"], extra_not=[CROSS], no_text=NO_LETTERS, narration=cut("4-18", None, "官兵跪了一地")),
 P("4-18b", ["aporat"], "A pitch-dark warship corridor. The elderly priest in crimson vestments walks forward holding up a small lamp that glows with a pearly light; "
   "soldiers in grey uniforms kneel on both sides, reaching for the hem of his robe.",
   [APORAT + "，举着一盏珍珠色的灯", "黑暗走廊两边士兵跪了一地"], extra_not=[CROSS], no_text=NO_LETTERS, narration=cut("4-18", "官兵跪了一地")),
 P("4-19", ["wienis", HO], "A palace study lit only by a pearly lamp. The swarthy regent with the hooked nose, face twisted with rage, fires a hand weapon at the seated older mayor; "
   "the beam stops at a faint glowing shimmer of light that surrounds the mayor's whole body. The mayor sits calmly, smiling slightly. Exactly two people.",
   ["一个皮肤黝黑、鹰钩鼻、穿暗红黑长袍的男人，持枪射击，面目狰狞", HARDIN_O + "，坐着，神情平静", "射出的光束在坐着的人身边被挡住"], (2, 0), should=["坐着的人周身有一层淡淡的光"], extra_not=[NO_BLOOD]),
 P("4-20", [SO], VAULT.replace("rows of plain chairs face", "every chair is filled and three more rows of people stand at the back, all facing") +
   "; inside the glass cubicle, the old man in the wheelchair speaks.",
   ["穹窿里坐满了人", "玻璃室里坐轮椅的白发老人"], should=["后面还站着人"]),
 P("4-21", [HO], "The same stone vault after the crowd has left: chairs pushed askew, the glass cubicle empty and bright. The tall, lean, broad-shouldered older mayor with thinning grey hair sits alone among the empty chairs, "
   "leaning back, thoughtful. Exactly one person.",
   [HARDIN_O + "，独自坐在空椅子之间"], (1, 0)),
 # ---- part 2: Mallow
 P("4-22", [], "An empty temple of a science religion: a dim hall with a cold incense burner, an unlit altar machine and dusty empty benches.",
   ["空荡荡的神殿，香炉冷了", "长椅上一个人也没有"], (0, 0), extra_not=[NO_FACE]),
 P("4-23", ["sutt", "mallow"], "A government office. Above a desk floats a three-dimensional star map with a small cluster of red glowing stars. A thin precise secretary in a dark grey tunic "
   "points at the red cluster; facing him stands a big broad-shouldered trader in an ochre and brown merchant's coat, arms crossed. Exactly two people.",
   [SUTT + "，指着星图", MALLOW + "，抱着胳膊", "桌上浮着一团红色光点的立体星图"], (2, 0), extra_not=["瑟特看起来像女人"], no_text=NO_LETTERS),
 P("4-24", [], "The lounge of a trading starship. In the centre a dazed middle-aged man stands, " + PRIEST_DESC + "; crew members in grey uniforms around him, looking at him with sympathy.",
   [PRIEST, "飞船休息室，周围几个船员"], extra_not=[NO_BLOOD, CROSS]),
 P("4-25", ["trader:landed"], "A rundown spaceport field at dusk, seen side-on from a distance so the whole spacecraft fits in the frame: the trading spacecraft stands on its three landing legs, and a dense angry crowd of small shabby figures surrounds its base, shaking fists and waving torches.",
   [TRADER + "，立在支脚上", "一大群愤怒的小人围在飞船下面"], should=["飞船是横长的胶囊形（长约为高的两倍），不是方墩", "放下了登船跳板"], extra_not=[SEA]),
 P("4-26", ["mallow"], "Inside a starship at the open airlock. The big trader in the ochre merchant's coat stands firm with a hand weapon in his hand, turning away from a cringing man in a bright red cloak with gold trim; "
   "behind him two ship's officers in grey uniforms stare open-mouthed.",
   [MALLOW + "，手里拿着武器", "一个穿红斗篷的人", "军官们一脸惊愕"], extra_not=[NO_BLOOD, CROSS], no_text=NO_LETTERS),
 P("4-27", ["mallow", "twer"], "A starship cabin. The big trader in the ochre coat holds up a small silver-edged official letter scroll with a dry grin; beside him a round-faced man in a brown jacket "
   "looks at it, worried. Exactly two people.",
   [MALLOW + "，拿着一张镶银的信笺", TWER + "，在旁边"], (2, 0), extra_not=["信笺上有可读的文字"]),
 P("4-28", ["mallow", "argo"], "A shabby but gaudy presidential office. The big trader in the ochre coat holds out a necklace of beads glowing deep red and gold; an old balding dictator with a lank grey tuft "
   "of hair hanging to his shoulders, in a gaudy ceremonial jacket, reaches for it, eyes greedy. Exactly two people.",
   [MALLOW + "，递出一串发光的项链", ARGO + "，伸手去接，两眼发亮"], (2, 0)),
 P("4-29", [], "Close-up at a steel mill: a holstered sidearm hangs from a leather gun belt on a hook on the wall; on its grip, a small gilded plate engraved with " + EMBLEM + ". No hands, no people. Molten steel glows orange in the background.",
   ["特写：一把武器上有一块金色的徽章（太阳图案）", "背景是炼钢厂的橙色火光"], (0, 0), should=["太阳图案上叠着一艘星舰"], extra_not=["画面里看得见完整的人脸"], no_text=NO_LETTERS),
 P("4-30", ["onumbarr", "mallow"], "The doorway of a small lonely house at the edge of a dark forest. A very old man with long white hair in a worn dark blue coat opens the door, unafraid; "
   "outside stands the big trader in the ochre coat, his whole body surrounded by a faint shimmering glow of light. Exactly two people.",
   [ONUM + "，开门", MALLOW + "，周身一层淡淡的光"], (2, 0)),
 P("4-31", ["mallow"], "A colossal power generator six storeys tall inside a vast hall, ancient and humming, covered with pipes and dials; at its foot, a technician in a long robe "
   "and the big trader in the ochre coat look tiny, gazing up at it.",
   ["六层楼高的巨型发电机", "脚下站着一个穿长袍的技官和" + MALLOW]),
 P("4-32", ["mallow"], "A packed city council hall with tiered public galleries. The big trader in the ochre coat stands alone in the defendant's dock, chin up, defiant.",
   [MALLOW + "，站在被告席", "旁听席坐满了人"], extra_not=[DUP]),
 P("4-33", ["mallow"], "The council hall darkened; in the cleared centre floats a glowing three-dimensional hologram scene: a man in a red cloak between two officers, and the big trader drawing a weapon. "
   "The audience watches in silhouette.",
   ["大厅暗下来，中央浮着一团发光的立体影像", "影像里有一个穿红斗篷的人和几个军官"], extra_not=[CROSS], no_text=NO_LETTERS),
 P("4-34a", [], "A darkened hall filled by one gigantic glowing holographic hand, magnified many times, floating in the air; on the back of the hand, a small bright smudge of glowing light. "
   "Tiny silhouettes of an audience below.",
   ["一只放大得巨大的发光的手，浮在暗厅半空", "手背上一团发光的亮点"], (0, 0), extra_not=["亮点里能看出字母"], narration=cut("4-34", None, "而一路上劝他")),
 P("4-34b", ["twer"], "A council hall gallery. A round-faced man in a brown jacket shrinks down in his seat, sweating, eyes darting, as people around him turn to stare at him.",
   [TWER + "，缩在座位里冒汗", "周围的人转头盯着他"], narration=cut("4-34", "而一路上劝他")),
 P("4-35", ["mallow"], "A jubilant crowd lifts the big trader in the ochre coat onto their shoulders inside the council hall; through tall windows, a square packed with thousands of people.",
   [MALLOW + "，被人群扛在肩上", "大厅里人山人海"], should=["窗外广场也挤满了人"], extra_not=[DUP]),
 P("4-36", ["cruiser", "trader"], "Black space: the immense imperial starship fills most of the frame, seen close along its flank with the golden sun emblem large on its side; "
   "in front of it, the small trading spacecraft speeds away with its thrusters blazing, tiny beside the giant.",
   [CRUISER + "，占满大半个画面", "星舰侧面有太阳图案的徽章", "前面一艘小得多的" + TRADER + "，尾部喷着火在飞"], (0, 0), should=["背景是黑色太空"], extra_not=[NO_FACE, SEA, "小飞船像汽车、公交车或箱子（有轮子）"], no_text=NO_LETTERS),
 P("4-37", [], "A modest home kitchen: a cold dead stove, a dark lamp, a stopped washing machine; a housewife holds up a small kitchen knife that no longer works, looking at it in frustration.",
   ["家里熄火的炉子、不亮的灯", "一个主妇拿着小刀发愁"]),
 P("4-38", ["sutt"], "A mayor's office at dusk. Two guards in plain dark uniforms grip the arms of a thin man of fifty-five with a clipped grey moustache in a dark grey tunic and lead him toward the door; his face is flushed with anger as he looks back over his shoulder. Exactly three people.",
   [SUTT + "，被两个警卫抓着胳膊往门口带", "他回头，满脸怒气"], (3, 0), no_text=NO_LETTERS),
 P("4-39", [], "A great sunlit city square full of celebrating people with banners (no writing on them); high above the crowd, the dark silhouettes of three tall statues side by side.",
   ["广场上庆祝的人群", "高处并排三尊雕像的剪影"], extra_not=["旗帜上有文字"]),
 # ---- part 3: Riose
 P("4-40", ["riose"], "A windswept frontier world: a young general in a deep crimson and gold uniform with a short cape steps out alone from a battered old ground car in front of an old stately mansion. Exactly one person.",
   [RIOSE + "，站在一辆旧车旁", "面前一栋古旧的大宅"], (1, 0), no_text=NO_LETTERS),
 P("4-41", ["barr", "riose"], "An old nobleman's study lined with small dark book-reels. On the wall hangs a metal belt whose buckle is a small walnut-sized oval; the young general in crimson reaches up to take it, "
   "while the old nobleman with a short white beard watches from his chair. Exactly two people.",
   [RIOSE + "，伸手去拿墙上的一条腰带", BARR + "，坐着看", "腰带扣是胡桃大小的椭圆体"], (2, 0)),
 P("4-42", ["barr", "riose"], "The same study, glowing walls. The young general in crimson and the old nobleman with a short white beard stand face to face; the general takes one step back, his jaw set, defiant; the old man stands calm and grave. Exactly two people in the room, nobody else.",
   [RIOSE + "，神情倔强", BARR + "，神情严肃"], (2, 0), extra_not=[DUP], no_text=NO_LETTERS),
 P("4-43", ["cleon2", "brodrig"], "A vast, gloomy imperial bedchamber. An ailing old emperor with a deeply wrinkled stern face, in purple and gold, lies propped up in an enormous bed; "
   "beside the bed stands a slender elegant courtier in a pale grey and silver high-collared uniform, speaking softly. Exactly two people.",
   [CLEON2, BRODRIG + "，站在床边"], (2, 0), no_text=NO_LETTERS),
 P("4-44", ["cruiser"], "Seen from a poor village on a small planet: a fleet of many identical imperial starships fills the sky high above, flying in a staggered formation with sky visible between them; "
   "on the ground, tiny villagers look up in awe.",
   ["天上有许多艘同样的" + CRUISER], should=["地上的人仰头看"], extra_not=[NO_FACE, SEA], no_text=NO_LETTERS),
 P("4-45", ["devers", "riose"], "An office carved out of bare rock. A tall trader with a neatly trimmed dark beard and a short leather jacket stands with his thumbs hooked in his belt, grinning carelessly; "
   "the young general in crimson sits behind a desk studying him. In the background an old man with a short white beard sits in a corner.",
   [DEVERS + "，两手勾着皮带，满不在乎", RIOSE + "，坐在桌后", "角落里一个白胡子老人"]),
 P("4-46", [], "A dark holographic star map: a ring of bright points of light closes in tightly around a small cluster of stars in the centre.",
   ["暗色的立体星图", "一圈光点收紧，围住中间一小团星"], (0, 0), extra_not=[NO_FACE, "图上有数字或字母"]),
 P("4-47", ["brodrig", "devers"], "A starship cabin. The slender courtier in pale grey and silver flings a sheaf of banknotes into the air with a contemptuous smile; the tall bearded trader bends to catch the scattering notes. Exactly two people.",
   [BRODRIG + "，把一叠钞票撒出去", DEVERS + "，弯腰去捡"], (2, 0), extra_not=["钞票上有可读的文字"]),
 P("4-48", ["barr", "riose"], "A rock-walled office. The young general in crimson bends over his desk reaching for a small metal capsule; behind him, the old man with a short white beard raises a heavy crystal cube "
   "with a tiny bust inside it high over his head with both hands. Exactly two people in the room, nobody else.",
   [RIOSE + "，弯着腰", BARR + "，双手高举一块水晶"], (2, 0), extra_not=[NO_BLOOD, DUP], no_text=NO_LETTERS),
 P("4-49", ["devers", "barr"], "Inside a small trading starship cabin. The tall bearded trader holds an opened small shiny metal sphere with a slip of paper sticking out of it; the old man with a short white beard reads the slip over his shoulder. Exactly two people.",
   [DEVERS + "，拿着一个打开的小金属球", BARR + "，在旁边读信"], (2, 0), extra_not=["信纸上有可读的文字"]),
 P("4-50", ["devers", "barr"], "An imperial government office: a large ragged hole has been blasted through the wall and a shaft of sunlight pours through the smoke; the tall bearded trader and the old man with a short white beard run out through a back door.",
   ["一个大胡子男人和一个白胡子老人", "墙上被打穿一个大洞"], should=["两人在往外跑", "阳光从洞口射进来"], extra_not=[NO_BLOOD], no_text=NO_LETTERS),
 P("4-51", ["barr", "devers"], "A small starship cabin. The old man with a short white beard, lying weakly on a cot, holds out a folded sheet of plain grey paper toward the tall bearded trader, who leans in to look. The paper shows only blurry grey blocks. Exactly two people.",
   [BARR + "，躺着，手里拿着一张纸", DEVERS], (2, 0), extra_not=["纸上有可读的文字或字母"]),
 P("4-52", ["devers"], "Close-up of the tall trader with a neatly trimmed dark beard in a small starship cabin, staring blankly, bewildered, mouth slightly open. Exactly one person.",
   [DEVERS + "，一脸茫然"], (1, 0)),
 P("4-53", ["cruiser"], "Seen from a festive city street: five identical imperial starships fly in a staggered formation, two above and three below, high across the sky in salute, clear sky visible between every ship; "
   "below, a dense crowd cheers in the streets.",
   ["城市上空几艘同样的" + CRUISER + "编队飞过", "下面街上有人群"], extra_not=[NO_FACE, SEA], no_text=NO_LETTERS),
 P("4-54", ["forell", "barr"], "A balcony at night above a glittering city. A heavy-set wealthy magnate in a dark suit takes a thick cigar from his mouth and speaks; the old man with a short white beard answers gravely. "
   "A tall bearded man stands a little behind them at the railing. A silent illustration.",
   [FORELL + "，拿着雪茄", BARR + "，神情严肃"], should=["后面栏杆边站着一个大胡子"], extra_not=[NO_BUBBLE]),
 P("4-55", [], "A vast imperial throne hall. A stern, wrinkled old emperor in purple and gold sits on a high throne, narrowing his eyes with cold suspicion; far below him, a young victorious general in a crimson and gold uniform bows deeply, a laurel wreath in his hand. Courtiers watch from the sides. Nobody holds a weapon.",
   ["高高的王座上，一个满脸皱纹的老皇帝眯着眼，神情猜疑", "下面一个穿深红军装的年轻将军在鞠躬"], extra_not=["画面里有人拿着枪或武器对准别人"], no_text=NO_LETTERS),
 P("4-56", [], "An empty, cavernous courtroom in cold light; draped over the rail of the defendant's dock hangs a deep crimson general's cape with gold trim. Nobody is there.",
   ["空荡荡的审判厅", "被告栏上搭着一件深红色的将军披风"], (0, 0), extra_not=[NO_FACE]),
 P("4-57", [], "A wide calm sea seen from above: small circular ripples spread on the surface, while beneath the surface one enormous dark swell moves the entire sea in a single direction.",
   ["平静的海面上一圈圈涟漪", "水面下一道巨大的暗浪"], (0, 0), extra_not=[NO_FACE]),
 # ---- end hook
 P("4-58", ["forell"], "A night balcony, festive lights below. The heavy-set wealthy magnate in a dark suit raises his thick cigar, smiling broadly and smugly. Exactly one person.",
   [FORELL + "，举着雪茄，神情得意"], (1, 0)),
 P("4-59", ["devers"], "The night balcony. The tall trader with a neatly trimmed dark beard turns his head toward the viewer, his face serious and grim. Exactly one person.",
   [DEVERS + "，转过头来，神情凝重"], (1, 0)),
 P("4-60", [], "A dim mine tunnel lit by one weak lamp; a pickaxe lies abandoned on the rocky floor. Nobody is there.",
   ["昏暗的矿坑", "地上一把丢下的十字镐"], (0, 0), extra_not=[NO_FACE, "画面里有人"]),
 P("4-61", [SO], VAULT.replace("rows of plain chairs", "rows of chairs filled with richly dressed people seen from behind") +
   "; inside the glass cubicle, the faint outline of an old man in a wheelchair is just appearing, half transparent.",
   ["穹窿里坐满了人（背影）", "玻璃室里正慢慢浮现一个坐轮椅的老人"]),
 P("4-62", [SO], VAULT.replace("rows of plain chairs", "rows of chairs filled with richly dressed people seen from behind") +
   "; inside the glass cubicle, an old white-haired man in a wheelchair sits clearly visible, a book on his knees, speaking.",
   ["穹窿里坐满了人（背影）", SELDON_O + "，在玻璃室里"]),
 P("4-63", [], TIMELINE + ".",
   ["一条横贯画面的刻度轴（等距的刻度线）", "发光的游标在最右端"], (0, 0), extra_not=["刻度上有数字", NO_FACE]),
]

ids = [p["id"] for p in panels]
assert len(ids) == len(set(ids))
script_ids = set(NAR)
covered = {re.sub(r"[ab]$", "", i) for i in ids}
assert covered == script_ids, (sorted(script_ids - covered), sorted(covered - script_ids))
import sys; sys.path.insert(0, ROOT + "panels/foundation")
import refs   # noqa: E402  reference-image instructions; they replace the text-only prompt of these panels
refs.apply(panels, refs.EP4)
spec = {"size": [1344, 768], "panels": panels}
json.dump(spec, open(ROOT + "panels/foundation/ep4.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(panels), "panels")
