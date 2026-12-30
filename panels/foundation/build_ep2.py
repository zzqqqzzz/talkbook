#!/usr/bin/env python3
# Builds panels/foundation/ep2.json: all EP2 panels in script order (scripts/foundation-ep2-zeroth-law.md, §8 picture table).
# Same conventions as build_ep1.py: describe only what is in the picture (no metaphors, no "no X"), at most two named
# characters in the foreground, the checklist in Chinese, counts only for figures that are not a crowd.
import json, re

ROOT = "/Volumes/work/workspace/talkbook/"
ep1 = {p["id"]: p for p in json.load(open(ROOT + "panels/foundation/ep1.json", encoding="utf-8"))["panels"]}
COMMON = ep1["1-18"]["checks"]["must_not"][:4]
NO_FACE = "画面前景有大的人物、人脸或半身像（这一格不该有具体人物）"

# --- narration per marker, from the script ---
txt = open(ROOT + "scripts/foundation-ep2-zeroth-law.md", encoding="utf-8").read().split("## 7.")[0]
txt = re.sub(r"^>.*$", "", txt, flags=re.M)
txt = re.sub(r"（[^）]*）", "", txt).replace("**", "")
parts = re.split(r"〔(2-\d+[a-z]?)〕", txt)
NAR = {}
for i in range(1, len(parts), 2):
    body = re.sub(r"^#.*$|^---$", "", parts[i + 1], flags=re.M)
    NAR[parts[i]] = re.sub(r"\s+", "", body)


def cut(pid, a, b=None):
    s = NAR[pid]
    i = s.index(a) if a else 0
    j = s.index(b) if b else len(s)
    return s[i:j]


# --- looks (checklist wording) ---
BALEY = "以利亚·贝莱：黑发、长脸、四十多岁的男人，穿灰褐色外套"
BALEY_OLD = "一个很老、骨瘦如柴的男人，白发稀疏，脸颊凹陷"
DANEEL = "机·丹尼尔：铜色短发、宽脸高颧骨、英俊的男人，浅青色衬衫"
GISKARD = "机器人吉斯卡：旧式铜色或铜灰色金属机器人，圆头，没有人脸，红色发光的眼睛（背影或侧面只看到一只也算）"
GLADIA_Y = "嘉蒂雅：娇小的年轻女子，浅金色短发，淡紫色长裙"
GLADIA_E = "嘉蒂雅：娇小的女子，浅金色或银白色短发，淡紫色长外衣"
FASTOLFE = "法斯陀夫：高个的老人，银发，白色和淡金色长袍"
AMADIRO = "阿玛狄洛：高大的男人，深色头发向后梳，冷冷的笑，黑银两色外套"
JANDER = "詹德：英俊的年轻男人，浅棕色短发，浅色衣服"
VASILIA_G = "小女孩：约十二岁，浅栗色头发扎成短马尾，青绿色罩衫"
VASILIA = "瓦西莉娅：娇小的女人，浅栗色头发向后束紧，神情冷硬，深锈红色高领外衣"
LEEBIG = "李比：瘦削的男人，深色头发梳得服帖，银灰色发亮的长袍"
MANDAMUS = "曼达玛斯：很高很瘦的年轻男人，长脸，深棕色短发，深灰色高领衣服"
HERBIE_SIL = "深灰色金属人形机器人的剪影，暗红色发光的眼睛"

# --- descriptions for the prompt ---
DANEEL_DESC = ep1["1-53"]["desc"]["daneel:caves"]
ENDERBY = ("a heavy-set middle-aged police commissioner with an ordinary round face, soft plump lips and thick "
           "old-fashioned glasses")          # same words as EP1 1-50/1-51, so he looks the same
ENDERBY_NOGLASSES = "a heavy-set middle-aged man with an ordinary round face and soft plump lips, squinting short-sightedly"
CHAIRMAN = "a short, stocky elderly man with a broad face, in a plain grey Auroran robe"
SOLARIAN_ROBOT = "tall plain dark-blue metal service robots with smooth featureless heads"
BALEY_DESC = ("a tired Earthman in his forties, long serious face, dark hair, deep-set brown eyes under heavy brows, "
              "slight stoop, wearing a plain rumpled grey-brown civilian overcoat of smooth unadorned cloth over a dark shirt")
FASTOLFE_DESC = ("a tall, genial elderly Auroran roboticist with a long kindly face, thin silver hair and friendly crinkled eyes, "
                 "wearing a long pristine white and pale gold Spacer robe")   # the cast's "large ears" drew pointed elf ears
GISKARD_DEAD = ("an old-fashioned humanoid robot of worn bronze metal, simple rounded head with no human face, "
                "two round eye lenses of dark grey glass, unlit and dead, segmented jointed limbs, broad simple torso")   # the cast look says "glowing red eyes"
NO_PATCH = "衣服的肩上或袖子上有补丁、肩章、臂章或徽章"
NO_ELF = "尖耳朵（像精灵的耳朵）"
AMADIRO_DESC = ("a tall, imposing Auroran politician with a hard smile, dark slicked-back hair, cold ambitious eyes, "
                "wearing a long plain black civilian frock coat with a thin silver edge along the collar")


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
    if "baley" in refs or "amadiro" in refs:
        ck["must_not"].append(NO_PATCH)
    if "fastolfe" in refs:
        ck["must_not"].append(NO_ELF)
    p = {"id": pid, "refs": refs, "scene": scene, "checks": ck}
    d = dict(desc or {})
    for ref, default in (("daneel:caves", DANEEL_DESC), ("baley", BALEY_DESC), ("amadiro", AMADIRO_DESC), ("fastolfe", FASTOLFE_DESC)):
        if ref in refs and ref not in d:
            d[ref] = default
    if d:
        p["desc"] = d
    return p


D = "daneel:caves"
panels = [
 # ---- cold open
 P("2-01", ["gladia:elder"], "Night on Aurora: a small, poised woman stands alone on a terrace of a graceful Spacer mansion, head tilted back, gazing up at a sky crowded with countless bright stars. Seen in three-quarter view, the starlight on her face. Exactly one person.",
   [GLADIA_E, "夜晚，满天星星", "她仰头看着星空"], (1, 0)),
 P("2-02", ["gladia:elder", D], "Night terrace under a starry sky. In the foreground, the small silver-blonde woman in profile, speaking quietly; beside her, a step behind, R. Daneel Olivaw stands calm and still, listening. Exactly two people.",
   [GLADIA_E, DANEEL, "两人并排站在夜空下"], (2, 0)),
 P("2-03", ["gladia:young"], "Intimate close-up of one single young woman filling the frame: her face with pale light-blonde hair and wide anxious eyes, and her hands raised before her chin, slowly pulling a long pale glove off her right hand, the bare fingers trembling. Plain soft dark background, nobody else.",
   ["一位浅金色头发的年轻女子（只拍脸和手）", "她正从右手上摘下一只手套", "神情紧张、不安"], (1, 0)),
 P("2-04", [], "A very long glowing horizontal timeline bar stretching across a starry deep-space background, with evenly spaced plain tick marks receding toward the right; a single small bright marker sits on the bar a short way in from the far left end.",
   ["一条横贯画面的刻度轴（等距的刻度线）", "轴上有一个发光的游标，靠近左端但不在最左端", "背景是星空或深空"], (0, 0), extra_not=["刻度上有数字", NO_FACE]),
 # ---- part 1: recap, Caves of Steel ending, Solaria
 P("2-05", [], "Three parallel horizontal bars of white light glowing in darkness, stacked one above another; far behind them, on a dark horizon, four enormous identical computer towers stand evenly spaced, their panels softly lit.",
   ["三条上下平行排列的横向光带", "远处有四座巨大的计算机塔"], (0, 0), extra_not=[NO_FACE]),
 P("2-06", ["baley", D], "Close-up of a handshake: two right hands clasped firmly. One sleeve is a rumpled grey-brown coat sleeve, the other a plain pale teal shirt sleeve. Behind the hands, out of focus, a grey steel city corridor. Only the hands and forearms are in frame.",
   ["两只手握在一起（握手特写）", "一只是灰褐色袖子，另一只是浅青色袖子"]),
 P("2-06b", [], "Dawn at the open sliding door of a pale Spacer dome house. In the foreground %s, his bare face without glasses, his empty hands raised in alarm; a single pair of round glasses tumbles in mid-air below his hands toward the floor. In the open doorway before him stands a tall man with short copper hair, drawn blurred and out of focus. Exactly two people." % ENDERBY_NOGLASSES,
   ["前景一个圆脸、微胖的中年男人，脸上没戴眼镜", "一副眼镜正在半空中往下掉", "敞开的门口站着一个模糊、看不清的高个子"], (2, 0),
   extra_not=["画面里有两副眼镜，或者他脸上还戴着眼镜"]),
 P("2-06c", ["baley", D], "A police commissioner's office at midnight. In the background, %s sits slumped at his desk with his face buried in his hands. In the foreground, walking out through the door side by side, arm in arm, Elijah Baley and R. Daneel Olivaw. Exactly three people." % ENDERBY,
   [BALEY, DANEEL, "贝莱和丹尼尔并肩（挽着手臂）往门外走", "背景里一个戴厚眼镜的胖男人瘫坐在桌后，双手捂着脸"], (3, 0)),
 P("2-07", [], "A narrow dead-end alley between tall smooth walls, completely filled from wall to wall by rows of identical metal service robots standing shoulder to shoulder, the far end blocked by a blank wall. Seen from the alley mouth, cold light.",
   ["一条死胡同（尽头是墙）", "胡同里挤满了机器人"], (0, None), extra_not=["画面里有人类（机器人不算）"]),
 P("2-08", ["baley", D], "Inside a small spaceship cabin with a dark porthole full of stars. Elijah Baley sits stiffly, gripping the armrests, uneasy; beside him R. Daneel Olivaw sits upright and calm. Exactly two people.",
   [BALEY, DANEEL, "飞船舱内（舷窗外是星空）", "两人并肩坐着"], (2, 0)),
 P("2-09", [], "High aerial view over a vast green estate on an empty planet: endless fields and orchards to the horizon, dotted with hundreds of tiny metal robots working the land, one small elegant mansion far away. Pure landscape seen from above.",
   ["从高空俯瞰广阔的庄园和田野", "田里散布着许多很小的机器人"], (0, None), extra_not=[NO_FACE]),
 P("2-10", [], "A spacious, elegant, empty room. A man in a long robe stands on the left talking with a raised hand. On the right, facing him, a glowing translucent life-size three-dimensional image of a woman, faintly transparent so the wall shows through her, edged with a thin line of light. Exactly two figures.",
   ["一个人站着说话", "对面是一个半透明、发着微光的立体人像（看得见后面的墙）"], (None, 0), extra_not=["半透明的人像看起来是实体的真人"]),
 P("2-11", ["gladia:young", "baley"], "An empty room seen from the side. On the left, Elijah Baley stands in profile facing right. On the right, facing him, a glowing translucent life-size image of a small young woman with pale light-blonde hair in a lilac gown, tense and anxious, arms held close, the wall visible through her. Only these two figures in the whole picture.",
   [GLADIA_Y, "她的影像是半透明、发着微光的", BALEY + "，侧面对着她"], (2, 0), extra_not=["画面里有第二个男人（包括背影）"]),
 P("2-11b", ["leebig"], "A dim robotics workshop on Solaria. Jothan Leebig, thin and rigidly upright, stands beside a large glowing translucent three-dimensional hologram of a sleek armed warship with no windows and no cockpit, studying it with a fixed, intense stare. Exactly one person.",
   [LEEBIG, "他身旁有一艘发光的立体投影战舰（半透明）"], (1, 0)),
 P("2-11c", [], "Close-up on a pale elegant Solarian floor: two slender woman's hands in lilac sleeves grip a long detached mechanical robot arm of dark-blue metal, holding it by the wrist and lifting it. The upper end of the arm is a clean shoulder joint with metal connectors and a few cut wires. Only the hands and sleeves of the woman are in frame, no face, no body. Nobody else.",
   ["一双女人的手（淡紫色袖子）握着一截金属机器手臂", "这截手臂是从机器人身上拆下来的（末端是关节接口或线缆）"], (None, None), extra_not=["画面里有女人的脸", "血", "这截金属手臂还连在一个机器人身上"]),
 P("2-11d", ["leebig", D], "Inside Jothan Leebig's study. Leebig has fallen to his knees on the floor in the foreground, hands raised before him as if to ward something off, eyes wide with terror, staring toward the open doorway, where R. Daneel Olivaw has just stepped in, calm and still. Exactly two people.",
   [LEEBIG + "，跪在地上，惊恐", DANEEL + "，站在门口"], (2, 0)),
 P("2-12", [], "A sleek silver spaceship climbing away from a green, sparsely settled planet into a dark sky, a thin trail of light behind it. Wide space view.",
   ["一艘飞船正离开一颗星球"], (0, 0), extra_not=[NO_FACE]),
 P("2-13", ["gladia:young", "baley"], "A bright open room. The small young woman with pale light-blonde hair stands in person, wearing long pale gloves, keeping a wide distance of many steps from Elijah Baley, who stands facing her. A wide empty floor between them. Exactly two people.",
   [GLADIA_Y, BALEY, "她戴着手套", "两人之间隔着一大段距离"], (2, 0)),
 P("2-14", ["gladia:young", "baley"], "Close-up: the small young woman with pale light-blonde hair, her right hand bare, gently brushes her fingertips across Elijah Baley's cheek; he stands very still, surprised. Exactly two people.",
   [GLADIA_Y, BALEY, "她的手指碰到他的脸颊"], (2, 0)),
 P("2-15", ["baley", "gladia:young"], "Two-shot: Elijah Baley, worn and tired, and the small young woman with pale light-blonde hair face each other; he looks older and heavier beside her youthful face. Soft light. Exactly two people.",
   [BALEY, GLADIA_Y, "两人面对面"], (2, 0)),
 P("2-16", ["baley"], "A cramped grey office in an underground Earth city. Elijah Baley sits at a desk with a lit pipe, a thin curl of smoke rising, looking across at a superior official seen only from behind, a dark shape in the foreground. Exactly two people.",
   [BALEY, "贝莱叼着或拿着烟斗", "前景有一个人的背影（上司）"], (2, 0)),
 P("2-17", [], "A single person sitting alone at a long empty dining table in a vast elegant hall, eating; all around the walls stand many tall metal service robots, silent and waiting. Cold, lonely mood.",
   ["一个人独自坐在长桌前吃饭", "四周站着很多机器人"], (1, None), desc={}, extra_not=["桌边坐着第二个人"]),
 P("2-18a", [], "Split composition. On the left, a lonely mansion on an empty estate under a pale sky. On the right, a gigantic enclosed steel city of stacked levels and domes. Between the two halves, a band of deep starry space.",
   ["左边：一座孤零零的庄园", "右边：一座巨大的钢铁城市", "中间是一道星空"], (0, 0), extra_not=[NO_FACE], narration=cut("2-18", "", "上司只听进去一半")),
 P("2-18b", ["baley"], "A grey Earth office seen from behind a desk: in the foreground, the back of a seated official in a plain dark suit, one hand raised in a dismissive wave. Facing him across the desk stands Elijah Baley, upright, jaw set, looking straight at him with stubborn, determined eyes. Exactly two people.",
   [BALEY, "桌后有一个人背对镜头，摆着手", "贝莱站着不走，神情坚定"], (2, 0), narration=cut("2-18", "上司只听进去一半")),
 # ---- part 2: Aurora
 P("2-19", [], "A pale, elegant Spacer plaza. On the ground lies a motionless handsome young man, perfectly still like a fallen statue; a crowd of tall, finely dressed Spacers stands around at a distance, staring down.",
   ["地上躺着一个一动不动的人", "周围站着一群人"], (None, 0)),
 P("2-20", ["jander"], "A quiet bright bedroom. A strikingly handsome young man lies on his back on a bed, perfectly still, his eyes open and empty, staring at nothing. Exactly one person.",
   [JANDER, "他躺着，一动不动", "眼睛睁着但空洞"], (1, 0), desc={"jander": "a strikingly handsome young man in his twenties with flawless smooth skin and fine regular features, short light brown hair, eyes open but blank and empty, wearing a simple pale Auroran tunic and trousers"}),
 P("2-21", [D, "jander"], "Two tall, strikingly handsome young men stand side by side against a glowing pale backdrop, both perfectly still and upright, seen almost as silhouettes with their features lit from one side. Exactly two people.",
   ["两个高个、英俊的男人并排站着", "两人都站得笔直、一动不动"], (2, 0)),
 P("2-22", ["fastolfe"], "Portrait of Han Fastolfe in his study, frowning, worried, one hand at his chin. Head and shoulders. Exactly one person.",
   [FASTOLFE, "皱着眉头"], (1, 0)),
 P("2-23", ["fastolfe"], "Han Fastolfe sits turning a small transparent crystal ornament in his fingers, thoughtful. Behind him, faint and ghostly like a memory, the dark silhouette of an old metal humanoid robot with two dull red glowing eyes. Exactly one person.",
   [FASTOLFE, "他手里拿着一个透明的小摆饰", "背后有一个淡淡的机器人剪影，暗红色的眼睛"], (1, 1)),
 P("2-24", [], "A vast glowing star map floating in darkness: thousands of tiny points of light, most of them hollow empty rings, a handful filled in. Cool blue light.",
   ["一张发光的星图", "上面有大量空心的小圆圈（空着的世界）"], (0, 0), extra_not=[NO_FACE, "星图上有数字或名字"]),
 P("2-25", ["fastolfe"], "Han Fastolfe stands before a large glowing star map, pointing at one small blue planet near its edge. Exactly one person.",
   [FASTOLFE, "他指着星图上的一颗蓝色星球"], (1, 0)),
 P("2-26", ["amadiro"], "Kelden Amadiro, tall and imposing, smiles confidently in the foreground. Behind him, on a wide green alien plain, half-built white towers stand wrapped in scaffolding, and lines of identical pale human-looking workers carry beams and climb the scaffolding.",
   [AMADIRO, "他在笑", "背后远处有搭着脚手架、正在盖的白色建筑，有人在干活"], (None, 0)),
 P("2-27a", ["amadiro", "fastolfe"], "Kelden Amadiro stands on a raised platform addressing a crowd of finely dressed Spacers, one arm raised. Far away in the background, small and alone at the edge of the plaza, a tall old man in a long white robe watches.",
   [AMADIRO, "他对着一群人讲话", "远处背景里有一个穿白袍的老人"], (None, 0), narration=cut("2-27", "", "这不只是"),
   desc={"fastolfe": "a tall, genial elderly man with a long face and thin silver hair, wearing a long white robe"}),
 P("2-27b", [], "The night side of planet Earth seen from orbit, realistic: the continents are blanketed by vast unbroken carpets of glittering city lights, huge grey steel domes catching the light, every coastline outlined in light.",
   ["从太空看地球（夜面）", "陆地上铺满了城市灯光"], (0, 0), extra_not=[NO_FACE], narration=cut("2-27", "这不只是")),
 P("2-28", ["baley", "amadiro"], "A formal council chamber with a long table and nobody else present. At the head of the table sits %s. In the foreground Elijah Baley stands, speaking firmly; across the table Kelden Amadiro glares at Baley in fury, jaw clenched, fists on the table, not smiling. Exactly three people." % CHAIRMAN,
   [BALEY, "阿玛狄洛：高大的男人，深色头发向后梳，黑色外套", "会议厅，长桌尽头坐着一个矮壮的老人", "阿玛狄洛脸色难看、生气（没有笑）"], (3, 0), desc={"amadiro": "a tall, imposing Auroran politician with dark slicked-back hair, his face twisted in anger, brows drawn down, lips pressed tight, glaring, wearing a long plain black civilian frock coat"}, extra_not=["画面里有第四个人"]),
 P("2-28b", ["amadiro", "jander"], "Inside Gladia's quiet, elegant Auroran house, daylight. Kelden Amadiro, tall in a long black coat, stands leaning forward, questioning intently. Facing him stands a strikingly handsome young man, perfectly still and upright, answering patiently. Through a large window in the background, far away and tiny, a man and a woman stroll together across a lawn. Exactly two people in the room.",
   ["阿玛狄洛：高大的男人，深色头发向后梳，黑色外套，在盘问", JANDER + "，站着", "窗外远处有一男一女在散步（很小）"], (None, 0), extra_not=["画面里有裸体或半透明的人形"],
   desc={"jander": "a strikingly handsome young man in his twenties with flawless smooth skin and fine regular features, short light brown hair, calm attentive eyes, wearing a simple pale Auroran tunic and trousers", "amadiro": "a tall, imposing Auroran politician with dark slicked-back hair, cold intent eyes, serious and scrutinizing, wearing a long plain black civilian frock coat"}),
 P("2-28c", ["baley"], "A violent thunderstorm at night in open Auroran countryside. A small futuristic teardrop-shaped air-car with short stubby wings and no wheels rests dark and lifeless on the wet grass. Beside it Elijah Baley crouches alone on the ground, drenched, hair plastered down, hunched against the rain and wind. Out of the rain behind him, several tall slender metal robots stride toward him, their outlines lit by a flash of lightning.",
   [BALEY + "（被雨淋透，蹲在地上）", "夜里，暴风雨、闪电", "旁边停着一辆熄了灯的流线型小飞行器", "雨里有几个机器人"], (1, None), extra_not=["画面里有第二个人类", "车是一辆带轮子的普通汽车"]),
 P("2-29", ["baley", "giskard"], "Under a large leafy tree in open countryside. Elijah Baley sits on the grass hugging his knees; facing him, seated on the grass, the old bronze-grey robot R. Giskard Reventlov, its two eyes glowing a faint dull red.",
   [BALEY, GISKARD, "两人在一棵大树下，面对面坐着"], (1, 1)),
 P("2-30", ["baley"], "Medium close-up of Elijah Baley sitting under a tree, leaning forward and pointing his index finger straight at the viewer, eyes narrowed in a hard, certain, accusing glare. Exactly one person.",
   [BALEY, "他伸出食指指着前方（指着镜头）", "神情严厉、在指认"], (1, 0)),
 P("2-31", ["vasilia:girl", "giskard"], "Memory scene in warm faded colours: a workshop. A serious girl of about twelve with light chestnut hair in a short ponytail sits beside the old bronze-grey robot R. Giskard Reventlov, working with a small tool at an open panel in its arm.",
   [VASILIA_G, GISKARD, "女孩在摆弄机器人身上打开的面板"], (1, 1), desc={"vasilia:girl": "a small, slight, serious girl of about twelve with a heart-shaped face, light chestnut-brown hair tied back in a short ponytail, wearing a simple teal Auroran smock over pale trousers"}),
 P("2-32", ["giskard"], "Extreme close-up of the old bronze-grey robot's head, two eyes glowing dull red. Far in the dark background, a small human-like figure standing still, its outline fading into shadow.",
   ["机器人金属脸部特写，两只暗红色的眼睛", "远处背景有一个渐渐暗下去的人影"], (None, 1)),
 P("2-33", ["giskard"], "The old bronze-grey robot R. Giskard Reventlov seen from behind in the foreground, its head turned slightly. Far away in a pale space, three small separate human silhouettes stand apart; from the robot a faint thin red line of light reaches toward each of them.",
   [GISKARD + "（背影或侧影）", "远处有三个小小的人影", "有细细的红色光线从机器人伸向远处的人影"], (None, 1)),
 P("2-34", [], "Split composition. On the left, a towering curved wall of steel plates and rivets, the outside of a giant city dome. On the right, a perfect circle of identical tall metal robots standing shoulder to shoulder around an empty patch of garden.",
   ["左边：一道巨大的钢铁墙", "右边：一大群机器人排成弧形或一圈"], (0, None), extra_not=[NO_FACE]),
 P("2-35", ["giskard"], "The old bronze-grey robot stands on a hill seen from behind, looking out over a vast crowd of tiny human silhouettes filling a plain below; faint glowing geometric lines and curves float over the crowd like a hidden pattern.",
   [GISKARD + "（背影）", "远处平原上是一大群很小的人影", "人群上方或周围有淡淡的发光线条"], (None, 1)),
 P("2-36", ["baley", "giskard"], "Under a large leafy tree, Elijah Baley shakes hands with the old bronze-grey robot R. Giskard Reventlov; his human hand clasping its metal hand.",
   [BALEY, GISKARD, "两人握手（人手握着金属手）"], (1, 1)),
 P("2-37", ["baley:old", D], "A dim, quiet room. A very old, gaunt man lies under a blanket inside a transparent glass medical capsule, his eyes open. Beside the capsule, R. Daneel Olivaw sits close, leaning in, listening. Exactly two people.",
   [BALEY_OLD + "，躺在一个透明的胶囊（舱）里", DANEEL, "房间很暗"], (2, 0), desc={"baley:old": "a very old, gaunt, emaciated man near death, sunken cheeks, thin white hair, pale cracked lips, lying under a blanket"}),
 # ---- part 3: the Zeroth Law
 P("2-38", [], "An immense woven tapestry of intricate many-coloured abstract patterns hangs vertically on a tall stone wall, filling the frame from top to bottom; from the middle of its bottom edge a single long loose thread dangles straight down in the air.",
   ["一大幅编织的锦/挂毯，竖着挂在墙上（不是铺在地上的地毯）", "下缘垂下来一根线"], (0, 0), extra_not=[NO_FACE, "挂毯上织着人像或文字"]),
 P("2-39", [], "Deep space: a bright chain of many small new green and blue planets strung across the foreground like beads; far in the background, a few large dim, old, grey worlds.",
   ["前景一串明亮的小星球", "远处几颗暗淡的大星球"], (0, 0), extra_not=[NO_FACE]),
 P("2-40", [], "An empty mansion and estate under a grey sky, overgrown gardens, wide empty paths; only a few tall dark-blue metal service robots walk among the buildings. A deserted, abandoned mood.",
   ["空荡荡的庄园", "只有几个机器人在走动"], (0, None), extra_not=[NO_FACE]),
 P("2-41", ["gladia:elder"], "On a grey landing field. In the foreground, the small silver-blonde woman in a lilac coat-dress strides forward, her arm thrust out toward a towering dark-blue metal robot, commanding it to stop; the robot's raised metal arm halts in mid-air above a young man in a plain rugged jumpsuit who cowers behind her. Exactly two people and one robot.",
   [GLADIA_E, "机器人举着手臂", "一个穿工作服的年轻人在躲", "嘉蒂雅在前面，伸手朝机器人喝止"], (2, 1)),
 P("2-42", [D], "Portrait of R. Daneel Olivaw facing the viewer, calm and perfectly composed, soft grey light. Head and shoulders. Exactly one person.",
   [DANEEL, "正脸，平静"], (1, 0)),
 P("2-43", ["vasilia"], "An elegant Auroran room. In the foreground, a small slight woman with chestnut hair pulled severely back stands with a cold hard look, pointing; behind her, four tall metal robots march in through a wide doorway.",
   [VASILIA, "她身后有四个机器人从门口走进来"], (1, 4)),
 P("2-44", [D, "giskard"], "Two figures face each other closely in a dim room: R. Daneel Olivaw, calm and intent, and the old bronze-grey robot R. Giskard Reventlov, its dull red eyes glowing. Profile two-shot.",
   [DANEEL, GISKARD, "两人面对面"], (1, 1)),
 P("2-45", ["giskard"], "The old bronze-grey robot R. Giskard Reventlov stands with head slightly bowed, its red eyes dimmed. Behind it, faint and ghostly like a memory, ranks of marching soldiers and burning cities.",
   [GISKARD, "背后淡淡地叠着行军的队伍或燃烧的城市"], (None, 1)),
 P("2-46", ["vasilia"], "An elegant Auroran room. The small slight woman with chestnut hair sits slumped on the floor against a wall, eyes vacant and dazed; around her four tall metal robots stand frozen, motionless.",
   [VASILIA, "她瘫坐在墙边，眼神茫然", "周围的机器人一动不动地站着"], (1, None)),
 P("2-47", [], "A dark underground chamber deep in rock. A large compact machine with rows of small round indicator lights, the lights coming on one after another from left to right, casting a faint glow on the rough stone walls.",
   ["地下的岩洞或石室", "一台机器上有一排小指示灯"], (0, 0), extra_not=[NO_FACE]),
 P("2-48", ["mandamus", D], "A dark underground chamber with a large machine. Only three people are in the chamber. Levular Mandamus reaches out and presses a control on the machine. Beside him, R. Daneel Olivaw stands frozen mid-step. On the floor between them lies a tall man in a black and silver coat, unconscious. Nobody else, the rest of the chamber empty.",
   [MANDAMUS, "他伸手按机器上的控制钮", DANEEL + "，僵在原地", "地上躺着一个人"], (3, 0), extra_not=["画面里还有第四个人（站着或坐着）"]),
 P("2-49", [], "The whole planet Earth as a perfect sphere floating in black space, realistic blue oceans and white clouds, with a very faint pale greenish glow shimmering over its land. Stars around it. Calm, cold, wide.",
   ["从太空看地球，是一个完整的圆球", "地球表面泛着淡淡的光晕"], (0, 0), extra_not=[NO_FACE, "地球被画成扁的、椭圆的，或像一张平面地图"]),
 # ---- end hook
 P("2-50", ["giskard"], "The old bronze-grey robot R. Giskard Reventlov sits heavily in a chair, slumped, one metal hand pressing on the armrest as if trying to rise; its red eyes are dim.",
   [GISKARD, "坐在椅子上，站不起来的样子"], (0, 1)),
 P("2-51", [D, "giskard"], "R. Daneel Olivaw stands with his eyes closed, still, beside the old bronze-grey robot slumped in a chair, whose red eyes glow very faintly, fading.",
   [DANEEL + "，闭着眼睛", GISKARD + "，坐在椅子上，眼睛的红光很弱"], (1, 1)),
 P("2-52", [D, "giskard"], "A dim room. The old bronze-grey robot R. Giskard Reventlov sits slumped and lifeless in an armchair, its eye sockets dark and unlit. R. Daneel Olivaw, a man with short copper hair, kneels on one knee on the floor beside the armchair, holding the robot's limp metal hand in both of his hands, looking up at it. One robot and one man.",
   [DANEEL + "，单膝跪在椅子边", "他握着机器人的金属手", "椅子上的机器人眼睛是暗的（不发红光）"], (1, 1), desc={"giskard": GISKARD_DEAD}),
 P("2-53", ["giskard"], "Extreme close-up of the old bronze-grey robot's metal face in deep shadow: its two round eye lenses are dark grey glass, unlit and dead, with only a tiny last speck of dim ember at the centre of one.",
   ["机器人金属脸部特写", "眼睛是暗的，没有明亮的红光"], (0, 1), desc={"giskard": GISKARD_DEAD}),
 P("2-54", [D], "R. Daneel Olivaw stands alone, small, seen from behind and slightly to the side, before an immense spiral galaxy filling the whole sky. Exactly one person.",
   [DANEEL + "（背影也可）", "背后是巨大的银河（旋涡星系）"], (1, 0)),
 P("2-55", [], "A whole round planet seen from far away in space, half in sunlight and half in night, with a thin hazy blue atmosphere at its rim: its entire surface is one endless city of countless small rounded metal domes, like the skin of a pearl, the night half glittering with millions of tiny city lights. Smooth, peaceful, majestic. Stars around it.",
   ["一颗完整的圆形行星（球体），有一层薄薄的大气", "整个表面是城市穹顶和灯光，看不见陆地和海洋"], (0, 0), extra_not=[NO_FACE, "像一座战斗空间站（有沟槽、炮口或巨大的凹盘）"]),
 P("2-56", [D], "R. Daneel Olivaw standing perfectly still, full figure, looking calmly straight at the viewer, against a dark starry background.",
   [DANEEL, "全身站立，一动不动", "看着镜头"], (1, 0)),
]

ids = [p["id"] for p in panels]
assert len(ids) == len(set(ids))
script_ids = set(NAR)
covered = {re.sub(r"[ab]$", "", i) if i in ("2-18a", "2-18b", "2-27a", "2-27b") else i for i in ids}
assert covered == script_ids, (sorted(script_ids - covered), sorted(covered - script_ids))
spec = {"size": [1344, 768], "panels": panels}
json.dump(spec, open(ROOT + "panels/foundation/ep2.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(panels), "panels")
