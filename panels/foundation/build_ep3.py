#!/usr/bin/env python3
# Builds panels/foundation/ep3.json: all EP3 panels in script order (scripts/foundation-ep3-seldons-math.md, §8 picture table).
# Same conventions as build_ep2.py: describe only what is in the picture (no metaphors, no "no X"), at most two named
# characters in the foreground, the checklist in Chinese, counts only for figures that are not a crowd.
# Hummin and Demerzel never share a panel (works §4); the memorial figure (3-60) is seen only from behind.
import json, re

ROOT = "/Volumes/work/workspace/talkbook/"
ep1 = {p["id"]: p for p in json.load(open(ROOT + "panels/foundation/ep1.json", encoding="utf-8"))["panels"]}
COMMON = ep1["1-18"]["checks"]["must_not"][:4]
NO_FACE = "画面前景有大的人物、人脸或半身像（这一格不该有具体人物）"
NO_ROBOT_FACE = "画面里出现机器人或金属人"
NO_BOY = "谢顿看起来像少年或小孩（脸太稚嫩、个子像孩子）"
NO_STAR = "皇帝胸前或衣领上有星形的大徽章"
DUP = "同一个具名人物在画面里出现两次（例如一个在前景、一个在远处）"

# --- narration per marker, from the script ---
txt = open(ROOT + "scripts/foundation-ep3-seldons-math.md", encoding="utf-8").read().split("## 7.")[0]
txt = re.sub(r"^>.*$", "", txt, flags=re.M)
txt = re.sub(r"（[^）]*）", "", txt).replace("**", "")
parts = re.split(r"〔(3-\d+[a-z]?)〕", txt)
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
SELDON_Y = "谢顿：三十出头、圆脸、深色短发的男人，蓝灰色短上衣"
SELDON_M = "谢顿：四五十岁、圆脸、深色头发的男人，深蓝灰色长袍"
SELDON_60 = "谢顿：六十岁左右、头发花白的男人"
SELDON_O = "坐在轮椅上的白发老人"
HUMMIN = "夫铭：相貌普通、神情严肃的中年男人，深褐色短发，棕色上衣、深色长外套"
DEMERZEL = "丹莫刺尔：高大壮硕、脸庞方正的男人，深色头发向后梳，深绿和金色的高领长袍"
DORS = "铎丝：红金色短卷发的年轻女子，深绿色紧身外套和长裤"
CLEON = "克里昂一世：三十多岁的皇帝，深色卷发，白、金、紫色的华丽长袍"
RAYCH_B = "芮奇：十二岁左右的瘦小男孩，深色卷发，破旧宽大的灰衬衫"
RAYCH_A = "芮奇：矮壮的年轻男人，深色卷发，浓密的黑色八字胡"
RAYCH_SHAVED = "一个矮壮的年轻男人，深色卷发，没有胡子，穿绿色园丁上衣"
AMARYL = "雨果：年轻男人，浓密的八字胡两端上翘"
RASHELLE = "芮喜尔：丰满的中年女人，头发略带灰白、盘成华丽的发髻，酒红和金色的华丽长裙"
THALUS = "中士：魁梧的大块头士兵，长长的弯曲金色八字胡，暗红色制服"
JORANUM = "九九：高大、身体松软的男人，圆脸，浓密的沙色头发，灰色连身服"
GRUBER = "葛鲁柏：秃顶、头皮发红、只剩几缕沙色头发的中年园丁，绿色工作服"
LINN = "林恩：高个子、皮肤很白的男人，浅灰色上衣"
WANDA = "小女孩：七八岁，淡褐色直发，浅黄色裙子"
RITTAH = "一个很矮很胖的老妇人，圆脸，深色披肩"
SUNMASTER = "一个完全没有头发的老人，锐利的蓝眼睛，白色长袍"

# --- descriptions for the prompt ---
SELDON_60_DESC = ("a man of about sixty, short at about 1.73 metres, round lined face, greying very dark hair, tired kind eyes, "
                  "wearing a long plain dark blue-grey scholar's robe")
SELDON_MYCOGEN = ("a man of thirty-two with a smooth round face, his whole head covered by a tight smooth flesh-coloured skin cap "
                  "so that he looks completely bald, wearing a loose plain white kirtle robe with a belt")
DORS_MYCOGEN = ("a slim young woman with a round face and full lips, her whole head covered by a tight smooth flesh-coloured "
                "skin cap so that she looks completely bald, wearing a loose plain grey-white kirtle robe with a belt")
RAYCH_SHAVED_DESC = ("a short, wiry, muscular young man of about twenty, dark curly hair, clean-shaven upper lip, "
                     "wearing a loose green palace gardener's smock with a hood thrown back")
SUNMASTER_DESC = ("a stern, very old man who is completely hairless, no eyebrows, sharp piercing blue eyes, "
                  "wearing a long plain white robe with a wide red sash")
TIMELINE = ("A very long glowing horizontal timeline bar stretching across a starry deep-space background, with evenly spaced "
            "plain tick marks receding toward the right; a single small bright marker sits at the very far right end of the bar")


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
    ck["must_not"] = mn + (extra_not or [])
    if "seldon:young" in refs:
        ck["must_not"].append(NO_BOY)
    if "cleon1" in refs:
        ck["must_not"].append(NO_STAR)
    p = {"id": pid, "refs": refs, "scene": scene, "checks": ck}
    if desc:
        p["desc"] = dict(desc)
    return p


SY, SM, SO = "seldon:young", "seldon:middle", "seldon:old"
HU, DE = "daneel:hummin", "daneel:demerzel"
panels = [
 # ---- cold open
 P("3-01", [], "A whole round planet seen from far away in space, half in sunlight and half in night, with a thin hazy blue atmosphere at its rim: its entire surface is one endless city of countless small rounded metal domes, like the skin of a pearl, the night half glittering with millions of tiny city lights. Smooth, majestic. Stars around it.",
   ["一颗完整的圆形行星（球体），有一层薄薄的大气", "整个表面是城市穹顶和灯光，看不见陆地和海洋"], (0, 0),
   extra_not=[NO_FACE, "像一座战斗空间站（有沟槽、炮口或巨大的凹盘）"]),
 P("3-02", ["cleon1", SY], "A vast, opulent imperial audience chamber. On a raised seat sits the young Galactic Emperor Cleon I; standing before him, a little below, the young mathematician Hari Seldon, hands at his sides, respectful but uneasy. Exactly two people.",
   [CLEON + "，坐着", SELDON_Y + "，站在他面前"], (2, 0)),
 P("3-03", [], "A glowing cloud of tiny blue-white points of light in darkness, like a swarm, dense at the centre and fading at the edges; one single bright point has a faint blurred trail, its path smeared and uncertain.",
   ["黑暗中一团发光的小光点（像一群）", "其中一个光点拖着模糊的轨迹"], (0, 0), extra_not=[NO_FACE]),
 P("3-04", [], TIMELINE + ", and a large round magnifying lens hovers over the last short stretch of the bar at the right end, enlarging it.",
   ["一条横贯画面的刻度轴（等距的刻度线）", "发光的游标在最右端", "最右端那一段被一块放大镜放大"], (0, 0), extra_not=["刻度上有数字", NO_FACE]),
 # ---- part 1: the Empire trilogy in two minutes
 P("3-05", [], "Deep black space with three distant stars far apart from each other, each one glowing with a soft halo of a different colour: amber, red and pale blue. Quiet, vast.",
   ["深空里三颗相隔很远的星，各自发着光"], (0, 0), extra_not=[NO_FACE]),
 P("3-06", [], "The bridge of an old starship: a young man in a dark spacer's jacket and a tall grey-haired older man in a long ruler's robe stand side by side at a wide viewport, seen from behind and the side, looking out at a vast dark nebula of black dust edged with glowing red gas. Exactly two people.",
   ["飞船舰桥，一个年轻人和一个灰发的年长男人并排站在舷窗前", "窗外是巨大的暗色星云"], (2, 0)),
 P("3-07", [], "Endless fields of tall fibre plants with vivid scarlet and golden blossoms under a blazing, too-bright white sun low in the sky, its glare washing the horizon. A few tiny distant figures of farm workers among the rows.",
   ["一望无际的作物田，开着鲜红和金黄的花", "天上一颗刺眼的太阳"], extra_not=[NO_FACE]),
 P("3-08", [], "Night. A small military aircraft dives steeply out of a dark sky toward a lonely star-shaped five-pointed stone building on a patch of dark ground; the building is bursting apart in a huge orange fireball. Far wider landscape glowing faintly.",
   ["夜空中一架飞机俯冲", "地面一座五角星形的建筑正在爆炸起火"], (0, 0), extra_not=[NO_FACE]),
 P("3-09", [], "A plain student bedroom at night: on the bedside table an old-fashioned handheld radiation counter with a small round dial and a short metal probe. Through the window beyond, a grey, barren, lifeless landscape under a dull sky.",
   ["床头柜上放着一个老式的手持辐射计数器", "窗外是灰暗荒凉的大地"], (0, 0), extra_not=[NO_FACE]),
 P("3-10", [], "A large three-dimensional holographic map of the spiral galaxy floating in a dark room: near its centre a small cluster of stars glows deep red, and the red spreads outward in rings across more and more stars.",
   ["一张立体的银河星图", "中心附近一小片星是红色的，红色向外一圈圈扩散"], (0, 0), extra_not=[NO_FACE]),
 P("3-11", [], "The same three-dimensional holographic map of the spiral galaxy, now almost entirely glowing deep red, with one point near the centre shining brightest of all.",
   ["立体银河星图几乎全被红色染满", "中心有一点最亮"], (0, 0), extra_not=[NO_FACE]),
 # ---- Seldon and the Emperor
 P("3-12", [SY], "A huge convention hall under a soaring metal dome, crowded with delegates in many styles of clothing. In the foreground, the young mathematician Hari Seldon looks around with alert curious eyes, a satchel strap across his chest, clearly a newcomer.",
   [SELDON_Y + "，在前景", "背景是穹顶下的大会场和人群"]),
 P("3-13", [SY], "Hari Seldon stands on a lecture stage, one hand raised mid-explanation; behind him a huge glowing display of smooth curves and bell-shaped probability distributions in blue light, with no numbers and no letters.",
   [SELDON_Y + "，站在讲台上", "身后是发光的曲线和钟形分布图"], (1, 0), extra_not=["图上有数字或字母"]),
 P("3-14", ["cleon1", SY], "The imperial audience chamber: Emperor Cleon I sits on an ornate throne, chin raised; Hari Seldon stands before him, shaking his head slightly with an apologetic open hand. Exactly two people.",
   [CLEON + "，坐在宝座上", SELDON_Y + "，站着"], (2, 0)),
 P("3-15", ["cleon1"], "In the foreground, Emperor Cleon I on his throne with a scornful little smile. Behind him, half hidden in the shadows of tall pillars, several courtiers in long robes and palace guards in sleek dark grey futuristic uniforms stand watching him.",
   [CLEON + "，带着冷笑", "他身后的阴影里站着几个侍从和卫兵"]),
 P("3-16", [SY], "Hari Seldon seen from behind walking alone out through a towering ornate palace gateway into a bright garden, small against the huge doors. Exactly one person.",
   [SELDON_Y + "（背影）", "走出高大的宫门"], (1, 0)),
 P("3-17", [DE, "cleon1"], "Inside the palace: the seated Emperor Cleon I listens with a frown, while the tall First Minister Eto Demerzel stands at his side, hands clasped behind his back, bending slightly to speak quietly near his ear. Exactly two people.",
   [DEMERZEL + "，弯腰低声说话", CLEON + "，坐着听"], (2, 0)),
 P("3-18", [], "Seen from high above at night, countless tiny points of warm light flow together across a dark plain like a wide glowing river with a clear overall direction; among them, a single point of light drifts off on its own, its course unclear.",
   ["无数小光点汇成一条发光的河流", "有一个光点单独偏离出去"], (0, 0), extra_not=[NO_FACE]),
 # ---- part 2: the flight
 P("3-19", [SY, HU], "A small sunlit park on Trantor with a fountain. Hari Seldon sits on a curved chair, tense, as two rough young men in loud clothes lean in over him menacingly. To one side, Chetter Hummin rises calmly from his seat to stand beside Seldon. Exactly four people.",
   [SELDON_Y + "，坐着", HUMMIN + "，站起来", "两个流里流气的年轻人逼近"], (4, 0)),
 P("3-20", [HU, SY], "Inside a sleek high-speed train carriage racing through a tunnel, streaks of tunnel lights flashing past the windows. Chetter Hummin sits facing Hari Seldon, speaking gravely; Seldon listens, stunned. Exactly two people.",
   [HUMMIN + "，神情严肃地说话", SELDON_Y + "，愣住", "窗外是飞驰而过的隧道灯光"], (2, 0)),
 P("3-21", ["dors", SY], "A university campus courtyard under a high dome, trees and low buildings. Dors Venabili smiles and holds out her hand in greeting to Hari Seldon. Exactly two people.",
   [DORS + "，伸出手", SELDON_Y], (2, 0)),
 P("3-22", [SY, "dors"], "A university library alcove: Hari Seldon sits slumped among tall stacks of small glowing book-reader tablets, rubbing his forehead in frustration; Dors Venabili leans on the table beside him. Exactly two people.",
   [SELDON_Y + "，被一大堆阅读板围着，很沮丧", DORS + "，在他旁边"], (2, 0)),
 P("3-23", [SY], "On top of the world-city's domes: an endless grey landscape of dome roofs with patches of scrubby wild vegetation under a heavy overcast sky, wind blowing. Hari Seldon lies curled up alone on the cold surface, shivering. Exactly one person.",
   [SELDON_Y + "，一个人蜷倒在地上", "灰色阴天，穹顶顶上的荒野"], (1, 0)),
 P("3-24", [SY, "dors"], "A dim, hushed sacred hall lit by a single shaft of light. In its centre stands a tall metal humanoid statue of a robot, gleaming dully. In the foreground two figures in white robes and tight bald skin caps gaze up at it, seen from behind and the side. Exactly two people and one metal statue.",
   ["昏暗的大厅中央立着一尊金属的人形机器人像", "前景两个人戴着光头头套、穿白袍，仰头看它"], (2, 1),
   desc={SY: SELDON_MYCOGEN, "dors": DORS_MYCOGEN}),
 P("3-25", [HU], "An austere white chamber. In the foreground, Chetter Hummin faces %s, speaking calmly and persuasively; the old man listens coldly. Behind them, small in the background, two figures in white robes wait." % SUNMASTER_DESC,
   [HUMMIN, SUNMASTER + "，面对着他"]),
 P("3-26a", ["amaryl"], "A hot, steamy industrial heat-sink level deep underground: shirtless workers sweat among huge pipes and vents in red light. In the foreground, a young worker with a thick moustache, its ends turned up, wipes his brow and looks up with eager, intelligent eyes.",
   [AMARYL + "（在热闾里可以光着上身）", "背景是蒸汽、管道和干活的工人"], narration=cut("3-26", None, "一个是街头")),
 P("3-26b", ["raych"], "A grimy crowded street in a poor sector of Trantor. In the foreground, a small streetwise twelve-year-old boy in a ragged oversized grey shirt leans against a wall, grinning cheekily.",
   [RAYCH_B, "破旧拥挤的街道"], narration=cut("3-26", "一个是街头")),
 P("3-27", ["rittah"], "A dim cluttered little room lit by a lamp. In the foreground a very short, stout old woman with full round cheeks sits telling a story, her hands raised, eyes half closed as if remembering. Two listeners sit opposite her, seen from behind.",
   [RITTAH + "，在讲故事", "对面坐着两个听的人（背影）"]),
 P("3-28", ["dors"], "A narrow grimy street. Dors Venabili stands poised in a fighting stance with a long knife in each hand. Facing her, a big burly man with a black moustache staggers back clutching his bleeding face, his own knife falling. A ring of roughs watches in shock in the background.",
   [DORS + "，双手各握一把刀", "对面一个大块头往后退"], extra_not=["画面里有大片的血"]),
 P("3-29", ["thalus"], "An open doorway in a modest apartment: a huge burly soldier stands filling the frame of the door, a long extravagantly curled blond moustache, crisp maroon uniform, polite but unmoving. Exactly one person.",
   [THALUS + "，站在门口"], (1, 0)),
 P("3-30", ["rashelle", SY], "A lavish palace room with ornate furniture. Rashelle leans toward Hari Seldon, talking eagerly with bright ambitious eyes; Seldon leans back, refusing, arms folded. Exactly two people.",
   [RASHELLE + "，热切地说话", SELDON_Y + "，抱着手臂拒绝"], (2, 0)),
 P("3-31", [], "Night over a sector of the world-city: a dense formation of sleek imperial jet aircraft sweeps low over the dome roofs and towers, their lights streaking.",
   ["夜空中一大队喷射机低飞掠过城市"], (0, 0), extra_not=[NO_FACE]),
 P("3-32a", ["thalus", "rashelle"], "A palace room. In the foreground, the huge blond-moustached sergeant holds out a hand weapon pointing past the viewer, his arm trembling, his face anguished. Beside him, Rashelle points furiously and shouts an order. Exactly two people.",
   [THALUS + "，举着武器，手在发抖", RASHELLE + "，在旁边厉声下令"], (2, 0), narration=cut("3-32", None, "芮喜尔捡起")),
 P("3-32b", ["rashelle", "raych", "dors"], "A palace room, a moment of action. On the left, Rashelle holds a hand weapon in both hands, hesitating. In the middle, a small skinny twelve-year-old boy with dark curly hair throws himself in front of her with arms spread wide, his face fierce and frightened, mouth shut, not smiling. From the right, Dors Venabili lunges in mid-leap toward Rashelle. Exactly three people. No blood, no one lying on the floor.",
   [RASHELLE + "，双手拿着武器，在迟疑", RAYCH_B + "，张开双臂挡在前面", DORS + "，从一侧扑过来"], (3, 0), extra_not=["画面里有血", "有人倒在地上", "男孩在笑"], narration=cut("3-32", "芮喜尔捡起")),
 P("3-33", [SY], "Hari Seldon sits in a chair in a ransacked palace room, a captured hand weapon resting loosely in his lap, staring into the distance, lost in a sudden thought. Exactly one person.",
   [SELDON_Y + "，坐在椅子上，手里松松地拿着武器", "眼神放空，像在想事情"], (1, 0)),
 P("3-34a", [], "A whole round planet floating in space, its surface divided into hundreds of irregular puzzle-like pieces, each piece a different colour; far behind it, the stars of the galaxy are pale and faded.",
   ["一颗圆形行星，表面分成几百块颜色不同的拼图", "背景的星空很淡"], (0, 0), extra_not=[NO_FACE], narration=cut("3-34", None, "先把川陀")),
 P("3-34b", [SY], "Inside a tall building at night: Hari Seldon stands at a big window, seen from behind and slightly to the side, looking down. Far below his feet spreads the endless glittering world-city of Trantor, layer upon layer of lit domes and towers to the horizon. Exactly one person.",
   [SELDON_Y + "，站在大窗前往下看（背影或侧面）", "脚下是一望无际、灯火通明的城市"], (1, 0), narration=cut("3-34", "先把川陀")),
 P("3-35", [SY, HU], "A quiet dim room. Hari Seldon and Chetter Hummin sit facing each other across a small table; Seldon leans forward, intent and searching; half of Hummin's grave face is in shadow. Exactly two people.",
   [SELDON_Y + "，身体前倾", HUMMIN + "，半张脸在阴影里"], (2, 0)),
 P("3-36", [SY, "dors"], "A softly lit room. Hari Seldon and Dors Venabili stand very close, facing each other; he looks at her tenderly, she looks back uncertain and moved. Exactly two people.",
   [SELDON_Y, DORS, "两人面对面站得很近"], (2, 0)),
 # ---- part 3: First Minister, the gardener and Dors
 P("3-37", [SM, "dors", "amaryl"], "A comfortable study at the university, eight years later. Only three people in the room. In the foreground, Hari Seldon, now in his forties, stands beside Dors Venabili. In the background, a young man with a thick upturned moustache sits at a desk computer, working. Nobody else.",
   [SELDON_M, DORS, "背景里一个留八字胡的年轻人在电脑前工作"], (3, 0), extra_not=[DUP]),
 P("3-38", ["joranum"], "Seen from low in the crowd, looking up at a high speaker's platform: one single politician stands at the front edge of the platform with both arms raised, speaking with a broad half-smile. Below him and beyond, filling the rest of the frame, a vast crowd of tiny figures with arms raised under the domes. Exactly one large figure in the picture.",
   [JORANUM + "，站在高台上演讲", "台下远处人山人海"], extra_not=[DUP],
   desc={"joranum": "a tall, broad politician with a round face, pale blue eyes and thick sandy hair, wearing a plain cool-grey one-piece jumpsuit"}),
 P("3-39", [SM, "raych:adult"], "A private study. Hari Seldon, in his forties, grips the shoulder of Raych, a short muscular young man with a bushy black moustache, and speaks to him earnestly, face to face. Exactly two people.",
   [SELDON_M, RAYCH_A, "谢顿郑重地对他说话"], (2, 0)),
 P("3-40", [], "A busy street in the world-city: scattered leaflets fly in the air and litter the pavement, and above the crowd a large glowing hologram shows the head and shoulders of a small boy speaking.",
   ["街上满地飞着传单", "人群上空有一个小男孩的全息投影"], extra_not=["传单或画面上有可读的文字"]),
 P("3-41", [DE], "A large holovision screen shows Eto Demerzel, the First Minister, at a podium, the corner of his mouth lifted in a small amused smile. In the foreground, the silhouettes of an audience, many of them laughing.",
   ["屏幕上是" + DEMERZEL + "，带着一点笑容", "前景是观众的剪影，有人在笑"]),
 P("3-42", [], "An austere white chamber: %s holds open a long document with both hands, reading it with a cold, contemptuous expression. Exactly one person." % SUNMASTER_DESC,
   [SUNMASTER, "双手展开一份文书，神情冰冷"], (1, 0), extra_not=["文书上有可读的文字"]),
 P("3-43", [], "An empty, softly lit palace office of the First Minister: a tall high-backed chair stands alone, and draped over its back hangs a long heavy black robe. The room is quiet and deserted, the door open onto an empty corridor.",
   ["空无一人的宫殿办公室", "一张高背椅上搭着一件黑色长袍"], (0, 0), extra_not=[NO_FACE]),
 P("3-44", [], "A dim room: a small dark opaque cube rests on a desk, and from it a three-dimensional cloud of glowing coloured curves and swirling lines spreads out into the air all around, filling the room with light. No numbers, no letters.",
   ["桌上一个深色的小立方体", "四周漂浮着发光的立体曲线"], (0, 0), extra_not=[NO_FACE, "光里有数字或字母"]),
 P("3-45", ["raych:adult"], "A sunny ceremony on the vast lawns of the imperial palace gardens, a crowd of gardeners and officials. In the foreground, a short muscular clean-shaven young man in a green gardener's smock stands stiffly, his eyes blank and glazed, staring at nothing.",
   [RAYCH_SHAVED, "眼神呆滞", "背景是皇宫御苑里的典礼和人群"], desc={"raych:adult": RAYCH_SHAVED_DESC}, extra_not=["他留着八字胡"]),
 P("3-46", ["raych:adult"], "Palace gardens. In the foreground, the clean-shaven young man in a green gardener's smock raises a hand weapon, his face blank. Just behind him, a woman gardener with freshly cropped short hair, her hood pulled back, fires her own weapon. A flash of light, no blood.",
   [RAYCH_SHAVED + "，举着武器", "他身后一个剪短头发的女园丁在开枪"], desc={"raych:adult": RAYCH_SHAVED_DESC}, extra_not=["画面里有血", "他留着八字胡"]),
 P("3-47", ["gruber"], "The foot of a grand curved marble staircase in a palace side hall. Mandell Gruber, the balding gardener in a green smock, crouches huddled against the wall, staring blankly in shock; a hand weapon lies on the floor at his feet. Exactly one person.",
   [GRUBER + "，缩在墙边发呆", "他脚边的地上有一把武器"], (1, 0), extra_not=["画面里有尸体或血"]),
 P("3-48", ["cleon1", SY], "The imperial audience chamber drawn entirely in faded grey monochrome tones like an old memory: Emperor Cleon I on his throne and young Hari Seldon standing before him, speaking. Exactly two people.",
   ["整个画面是褪色的灰色调", CLEON, SELDON_Y], (2, 0)),
 P("3-49", [SM], "Hari Seldon, in his fifties, walks out through a palace gate into daylight, carrying a folded official robe over his arm, his face calm and relieved. Exactly one person.",
   [SELDON_M + "（头发可以开始花白）", "走出宫门，手臂上搭着一件叠好的长袍"], (1, 0)),
 P("3-50", ["wanda"], "A dim study at night. A little girl of about eight with straight light brown hair sleeps curled up in a big leather armchair. Behind her, in the deep shadows across the room, two blurred tall male silhouettes stand talking.",
   [WANDA + "，蜷在大椅子里睡着", "背后阴影里有两个模糊的男人身影"]),
 P("3-51", ["linn"], "A research office. On the desk a small compact device with a row of glowing indicator lights. Standing beside it, a tall pale-skinned man in a light grey tunic rests one hand on it, smiling confidently. Exactly one person.",
   [LINN, "桌上一台亮着指示灯的小仪器"], (1, 0)),
 P("3-52", ["dors", "linn"], "An office. Dors Venabili sways unsteadily, one hand pressed to her forehead, her face strained; across from her, the tall pale man in grey stands with his hand on a small glowing device, smiling coldly. Exactly two people.",
   [DORS + "，扶着额头，站不稳", LINN + "，在她对面冷笑"], (2, 0)),
 P("3-53", ["dors"], "A dark silhouette of a slim woman with short curly hair lunging forward fast, one arm drawn back to strike, against a bright doorway. Exactly one person.",
   ["一个短卷发女子向前猛扑的剪影"], (1, 0)),
 P("3-54", [SM, "dors"], "A study. Hari Seldon, about sixty with greying hair, holds Dors Venabili in his arms as he lowers her onto a long couch; she is limp, her eyes still open; his face is stricken. Exactly two people.",
   [SELDON_60 + "，抱着她", DORS + "，无力地躺下"], (2, 0), desc={SM: SELDON_60_DESC}),
 P("3-55", ["dors"], "Close-up of Dors Venabili's face as she lies back on a couch cushion, her reddish-gold curls spread around her head, her eyes looking up tenderly at someone just out of frame. Exactly one person.",
   [DORS + "（脸部特写）", "她仰着脸，望着画面外的人"], (1, 0)),
 P("3-56", ["dors"], "The same close-up of Dors Venabili's face on the couch cushion, perfectly still, her eyes still open but empty and unseeing, the light gone from them. Exactly one person.",
   [DORS + "（脸部特写）", "眼睛睁着，但空洞、一动不动"], (1, 0)),
 # ---- end hook
 P("3-57", [], "Night: a grand university building with columns and a dome is on fire, flames and smoke pouring from its windows against a dark sky.",
   ["夜里，一座有柱廊和圆顶的大学建筑在燃烧"], (0, 0), extra_not=[NO_FACE]),
 P("3-58", [SO], "A frail old man with thin white hair sits in a plain wheelchair facing a small recording camera on a tripod, speaking to it. Behind him, through a tall window, a small lonely planet hangs in the black sky. Exactly one person.",
   [SELDON_O, "他面前有一台架在三脚架上的录影机"], (1, 0)),
 P("3-59", [SO], "A dim, empty research office. An old man with thin white hair sits in his wheelchair pulled right up to the desk, collapsed forward with his head and arms resting face-down on the desk top, eyes closed, motionless; under his hand on the desk, a small dark cube still faintly glowing. Exactly one person.",
   [SELDON_O + "，伏在书桌上", "他手里的小方块还发着微光"], (1, 0)),
 P("3-60", [], "A simple memorial hall, a large crowd of mourners seen entirely from behind, rows of heads. At the very back of the hall, near the doorway, one tall broad-shouldered man in a long dark green robe stands apart, also seen only from behind.",
   ["追悼会，人群全是背影", "最后面靠门口站着一个高大的人（背影）"], extra_not=["那个高大的人露出正脸", NO_FACE]),
 P("3-61", [], "Close view of the front row of a memorial hall from slightly behind: in the centre of the frame one single empty chair, softly lit, and on both sides of it mourners sit shoulder to shoulder, seen from behind; more filled rows behind them.",
   ["画面中央是一张空椅子", "空椅子两边都坐着人（背影）"], extra_not=[NO_FACE, "所有椅子都是空的"]),
 P("3-62", [], "A small, bleak planet seen from low orbit at its edge; on its surface, a single sealed windowless dome-shaped vault stands alone on a plain.",
   ["一颗荒凉的小行星", "地面上孤零零一座封闭的圆顶建筑"], (0, 0), extra_not=[NO_FACE]),
 P("3-63", [], TIMELINE + ".",
   ["一条横贯画面的刻度轴（等距的刻度线）", "发光的游标在最右端"], (0, 0), extra_not=["刻度上有数字", NO_FACE]),
]

ids = [p["id"] for p in panels]
assert len(ids) == len(set(ids))
script_ids = set(NAR)
covered = {re.sub(r"[ab]$", "", i) for i in ids}
assert covered == script_ids, (sorted(script_ids - covered), sorted(covered - script_ids))
spec = {"size": [1344, 768], "panels": panels}
json.dump(spec, open(ROOT + "panels/foundation/ep3.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(panels), "panels")
