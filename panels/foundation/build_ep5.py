#!/usr/bin/env python3
# Builds panels/foundation/ep5.json: all EP5 panels in script order (scripts/foundation-ep5-mule.md, §8 picture table).
# Same conventions as build_ep4.py: describe only what is in the picture, at most two named characters in the
# foreground, the checklist in Chinese, counts only for figures that are not a crowd.
# 5-01 .. 5-33 must not give away that the clown is the Mule: he is only a frightened clown there.
# The First Speaker of 5-43..45 (tall silhouette) is NOT the one of 5-59..62 (Palver, fifty years later).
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
txt = open(ROOT + "scripts/foundation-ep5-mule.md", encoding="utf-8").read().split("## 7.")[0]
txt = re.sub(r"^>.*$", "", txt, flags=re.M)
txt = re.sub(r"（[^）]*）", "", txt).replace("**", "")
parts = re.split(r"〔(5-\d+[a-z]?)〕", txt)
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
CLOWN = "瘦骨伶仃的年轻男人，大鼻子，橙色外套上有紫色补丁"
MAKEUP = "他脸上涂成白色、有红色圆球鼻头或马戏小丑妆"
MULE = "骡：瘦骨伶仃的男人，鼻子很大，黑色和深红色的高领衣服"
BAYTA = "贝泰：年轻女人，深色齐下巴的直发，铁锈色夹克"
TORAN = "杜伦：年轻男人，棕色鬈发，棕色皮夹克"
MIS = "米斯：矮胖、几乎秃顶的老人，灰色旧实验袍"
MISG = "米斯：干瘦、几乎秃顶的老人，灰色旧实验袍"
PRIT = "普利吉：高大冷峻的军人，深色短发，青绿色军装"
PRITM = "普利吉：高大冷峻的军人，深色短发，黑色军装"
INDBUR = "市长：矮小瘦弱的中年男人，青绿色礼服，奶油色绶带"
PRINCE = "皇储：大肚子的中年男人，戴插着长羽毛的帽子"
CHANNIS = "程尼斯：英俊的年轻人，黑色鬈发，紫红色外套"
ARKADY = "艾卡蒂：十几岁的金发女孩，奶油色上衣"
DARELL = "达瑞尔：头发花白的中年男人，深绿色外套"
ANTHOR = "安索：棕色鬈发的年轻人，灰蓝色外套"
MUNN = "孟恩：瘦高的中年男人，浅棕色开衫"
CALLIA = "嘉莉：穿粉色长裙的中年女人，盘着头发"
LORD = "卡尔根统领：高大魁梧的男人，深蓝色军装上有很多金色饰带"
PALVER = "帕佛：矮小敦实的老农夫，圆圆的红脸，浓密的白发往后梳"
SELDON_O = "坐在轮椅上的白发老人"
NOSE = "鼻子尖细得像木棍、匹诺曹那样夸张（正常的大鼻子可以）"
SPOIL = "穿橙色外套的瘦男人看上去威严、凶狠或像个统治者"
SEA = "飞船像海上的船（有平甲板、烟囱、桅杆、水线），或像飞机（有机翼、尾翼）"
TIMELINE = ("A very long glowing horizontal timeline bar stretching across a starry deep-space background, with evenly spaced "
            "plain tick marks receding toward the right; a single small bright marker sits at the very far right end of the bar")
VAULT = ("A bare stone vault chamber: rows of plain chairs face a large empty glass cubicle that fills half of the room, "
         "lit by a soft dim amber light")
FOUNDATION_SHIP = "sleek teal and cream bullet-shaped starships with smooth closed hulls"
BLACK_SHIP = "ugly matte-black wedge-shaped starships with smooth closed hulls"
RUINS = "the ruins of a planet-wide metal city: broken steel towers and torn metal plating under a pale sky"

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
    ck["must_not"] = mn + [NO_ROBOT, DUP] + (extra_not or [])
    if any(r.startswith("mule") for r in refs):
        ck["must_not"] += [NOSE, MAKEUP]
    p = {"id": pid, "refs": refs, "scene": scene, "checks": ck}
    if desc:
        p["desc"] = dict(desc)
    return p


CL, MC, MS, MG, PM, SO = "mule:magnifico", "mule:conqueror", "mis:main", "mis:gaunt", "pritcher:mule", "seldon:old"

panels = [
 # ---- cold open
 P("5-01", [], "A bright subtropical beach. One painfully thin young man with short dark hair, in a loose faded orange tailcoat with purple patches and brown trousers, does a handstand on the sand: both palms flat on the ground, head down, legs straight up in the air. Far behind him, three small holidaymakers in light robes watch.",
   ["海滩", "一个穿橙色外套的瘦男人在倒立，双手撑在沙地上"], extra_not=[MAKEUP], no_text=NO_LETTERS),
 P("5-02", [CL, "bayta"], "A bright beach. The painfully thin young man stands with drooping shoulders before the young woman, eyebrows raised in the middle, eyes wet, mouth turned down, a picture of sorrow; she looks at him kindly with a soft smile. Exactly two people.",
   [CLOWN, BAYTA], (2, 0), should=["男人神情愁苦", "女人神情温和"], extra_not=[SPOIL], no_text=NO_LETTERS),
 P("5-03", ["bayta"], "Close-up portrait on a beach in warm low sunlight: the young woman alone, head tilted slightly, smiling gently and openly, sea behind her. Exactly one person.",
   [BAYTA + "，温和地微笑"], (1, 0), no_text=NO_LETTERS),
 P("5-04", [], TIMELINE + ".", ["一条横贯画面的刻度轴（等距的刻度线）", "发光的游标在最右端"], (0, 0), extra_not=["刻度上有数字", NO_FACE]),
 # ---- part 1
 P("5-05", [], "A far-future city on another planet at dusk, seen in one tall view split by wealth. Above: soaring smooth slender towers and great teal domes of glass and pale metal, joined by curving sky bridges, glowing with golden light, small streamlined flying vehicles gliding between them. Below, in the deep shadow under the towers: a cramped poor district of worn, stained metal housing modules stacked on top of each other, patched panels, few dim lights, tiny people in the narrow passages.",
   ["上方是一座富丽的未来城市，高塔和圆顶亮着金色的灯", "下方是昏暗破旧的贫民区"], extra_not=[NO_FACE, "有电线杆、烟囱、木板房或带轮子的老式汽车"]),
 P("5-06a", ["bayta", "toran"], "Inside the small cockpit of a private spacecraft, a young couple sit side by side, leaning together and looking out through a large round window at a bright blue and gold planet ahead. Exactly two people.",
   [BAYTA, TORAN, "舷窗外一颗明亮的行星"], (2, 0)),
 P("5-06b", [], "Deep space above a bright blue and gold planet. Behind the planet looms one gigantic featureless black silhouette of the head and shoulders of a person, only an outline against the stars, no face, no details, mysterious and threatening.",
   ["一颗明亮的行星", "行星后面一个巨大的黑色人形剪影，看不见面目"], (None, 0)),
 P("5-07", ["toran", CL], "A beach. In front stands the young man in the brown leather jacket, holding a small pistol pointed at the sand, jaw set; close behind his shoulder the painfully thin man in the orange patched coat hides, terrified, peeking out. Exactly two people.",
   [TORAN + "，手里拿着一把小枪", CLOWN + "，躲在他身后，神情害怕"], (2, 0), extra_not=[SPOIL, NO_BLOOD], no_text=NO_LETTERS),
 P("5-08", ["toran"], "A beach with a crowd pulling back. A big dark-skinned, black-haired lieutenant in a purple uniform stands face to face with the young man in the brown leather jacket, who holds his chin up bravely; two soldiers in purple uniforms wait behind the officer.",
   ["一个深色皮肤、穿紫色军装的军官", TORAN + "，和军官面对面"], should=["后面有两名士兵"], no_text=NO_LETTERS),
 P("5-09", [], "A nightmarish imagined vision in swirling red smoke: a gigantic muscular bearded tyrant with long wild ginger hair, wearing pitch-black opaque round sunglasses, in black armour, towers over tiny cowering people seen from behind, one huge fist raised.",
   ["一个巨大强壮、红头发的男人", "他戴着黑色圆墨镜"], should=["脚下是很小的人"], extra_not=[NO_BLOOD]),
 P("5-10", ["pritcher"], "The open hatch of a small starship cabin at night: a tall, long-limbed, stern man in a plain dark civilian coat stands in the doorway, lit from behind, hands visible and empty. Exactly one person.",
   ["一个高大冷峻的男人站在舱门口", "深色短发，深色便装大衣"], (1, 0),
   desc={"pritcher": "a tall, long-limbed, hard-faced man of forty-three with a stern unsmiling angular face, close-cropped dark hair greying at the temples, wearing a plain dark civilian coat"}),
 P("5-11", ["pritcher", "bayta"], "A cramped starship cabin with a dining table. The tall stern man in a plain dark civilian coat leans over the table, speaking urgently in a low voice; the young woman in the rust jacket listens, alarmed. Empty dark wall at the upper left. Exactly two people.",
   ["一个高大冷峻、穿深色大衣的男人俯身说话", BAYTA + "，神情警觉"], (2, 0),
   desc={"pritcher": "a tall, long-limbed, hard-faced man of forty-three with a stern unsmiling angular face, close-cropped dark hair greying at the temples, wearing a plain dark civilian coat"}),
 P("5-12", [MS], "A cluttered bachelor's study heaped with book-reels and papers covered in blurry marks. The short stout old scientist waves a cigar triumphantly, excited by a discovery. Exactly one person.",
   [MIS + "，兴奋地比划", "凌乱的书房"], (1, 0), no_text=NO_LETTERS),
 P("5-13", [CL], "A dark concert hall seen from the stage side. The painfully thin young man in the orange patched coat plays a small boxy instrument covered in keys, held in both hands; above him the dark air blooms with ribbons of coloured light, floating crystal palaces and many tiny glowing dancing figures. Rows of dark silhouettes in the seats below.",
   [CLOWN + "，双手拿着一个有很多按键的乐器演奏", "空中满是彩色的光影"], extra_not=[SPOIL]),
 P("5-14", [], "Black starry space. A fleet of seven matte-black starships in formation fills the top half of the picture, red light glowing from their portholes; below them, one pale cream and teal starship drifts dark and motionless, tilted, surrounded. Every starship is a long smooth metal spindle, tapered at both ends, with panel lines and a row of many tiny portholes along its side. Pitch-black background with small white stars.",
   ["太空里许多艘黑色星舰", "一艘浅色星舰停在它们面前"], (0, 0), extra_not=[NO_FACE, SEA], no_text=NO_LETTERS),
 P("5-15", [SO], VAULT.replace("rows of plain chairs face", "rows of chairs filled with finely dressed people seen from behind face") + "; inside the glass cubicle an old white-haired man in a wheelchair speaks, a book on his knees.",
   ["石室里坐着很多人（背影）", SELDON_O + "，在玻璃室里"]),
 P("5-16", [], "Rows of finely dressed officials and traders sitting in a dim stone vault, seen from the front, looking at one another in confusion, frowning, whispering.",
   ["一排排坐着的人", "神情困惑，互相看着或交头接耳"], extra_not=[NO_BUBBLE]),
 P("5-17", [MS], "In a dim stone vault full of seated people, the short stout old scientist has jumped to his feet, mouth wide open, shouting angrily and pointing toward a glowing glass cubicle at the side.",
   [MIS + "，站着大喊"], should=["周围坐着的人吃惊地看他"], extra_not=[NO_BUBBLE, "他有红色圆球一样的鼻头"], no_text=NO_LETTERS),
 P("5-18", [MS], "A stone vault plunged into near darkness, only a faint grey light from a doorway. The short stout old scientist holds his wristwatch close to his eyes, horrified; around him dim figures check their own wrists.",
   [MIS + "，把手表凑到眼前", "四周很暗"], should=["旁边的人也在看手腕"], no_text=NO_LETTERS),
 P("5-19", [], "A dim stone vault. A very small thin middle-aged man in a teal formal suit with a cream sash lies unconscious on the stone floor, eyes closed; two officials in plain black suits kneel beside him and lift his shoulders; people behind them stand frozen in fear.",
   ["一个穿青绿色礼服、斜挎奶油色绶带的男人昏倒在地", "两个穿黑西装的人扶着他"], should=["后面的人神情恐惧"], extra_not=[NO_BLOOD, "有两个穿青绿色礼服的人"], no_text=NO_LETTERS),
 P("5-20", ["toran"], "A city street at dusk, the sky filled with huge matte-black disc-shaped starships descending. In the foreground the young man in the brown leather jacket runs toward the viewer, carrying in his arms an unconscious painfully thin man in a loose faded orange coat with purple patches, whose head and arms hang limp.",
   [TORAN + "，抱着或扛着一个昏迷的人奔跑", "被抱着的人穿橙色外套", "天上有许多黑色星舰"], extra_not=[SEA, MAKEUP], no_text=NO_LETTERS),
 # ---- part 2
 P("5-21", [], "A bleak underground factory canteen: long rows of tables, tired workers in grey overalls slump over untouched food, heads in their hands, a woman weeping.",
   ["地下食堂，一排排长桌", "工人们垂头丧气"], extra_not=[NO_FACE]),
 P("5-22", [], "The whole spiral galaxy seen against black space, with exactly two marked points: a bright steady teal star at one end of a spiral arm, and far across from it a dim, veiled violet glow half hidden in mist. Empty dark space at the upper left.",
   ["一整个旋涡星系", "一个明亮的光点和一个朦胧的光点"], (0, 0), extra_not=[NO_FACE]),
 P("5-23", ["pritcher"], "A small bright room in a palace at night. The tall stern man in plain dark clothes stands stiffly near the door, tense; facing him, a composed official in a plain black uniform lightly taps a hanging glass fishbowl with bright goldfish. Exactly two people.",
   ["一个高大冷峻、穿深色便衣的男人", "一个穿黑色制服、镇定的男人", "一个吊着的金鱼缸"], (2, 0),
   desc={"pritcher": "a tall, long-limbed, hard-faced man of forty-three with a stern unsmiling angular face, close-cropped dark hair greying at the temples, wearing plain dark workman's clothes"}),
 P("5-24", ["prince", "bayta"], "A dim decayed palace hall with a marble table. The pot-bellied prince with the feathered cap leans on the table with a smug smile, looking at the young woman in the rust jacket, who stands stiffly against the wall at some distance, glaring back with contempt. Exactly two people.",
   [PRINCE + "，得意地笑", BAYTA + "，站在墙边，怒视着他"], (2, 0), extra_not=["男人碰到了女人的身体"]),
 P("5-25", [CL], "A pitch-dark hall. The painfully thin young man in the orange patched coat plays a small boxy instrument covered in keys, held in both hands, his face lit from below; out of the darkness behind him rises a huge writhing serpent made of light, with metallic scales and a gaping mouth. Exactly one person.",
   [CLOWN + "，在黑暗里弹奏乐器", "他身后浮起一个发光的怪物"], (1, 0), extra_not=[NO_BLOOD]),
 P("5-26", [], RUINS[0].upper() + RUINS[1:] + "; in gaps where the metal has been peeled away, farmers plough brown soil among green wheat and grazing sheep; in the distance a cluster of intact, graceful old university buildings.",
   ["金属城市的废墟", "废墟之间的麦田或羊群"], should=["几个农民", "远处有完好的建筑"], extra_not=[NO_FACE]),
 P("5-27", [PM, "bayta"], "A plain room in an old library building. The tall stern officer in a black uniform sits upright with a teacup in his hand, speaking calmly; the young woman in the rust jacket sits opposite, pale and shocked. Exactly two people.",
   [PRITM + "，拿着茶杯", BAYTA + "，脸色苍白"], (2, 0), no_text=NO_LETTERS),
 P("5-28", [MG], "A deep dark library hall with endless shelves of book-reels. In the foreground, in a pool of light, the emaciated old scientist hunches over a glowing projector on a desk; far behind him in the shadows a small seated figure of a thin young man in an orange coat sits on the floor against the shelves, facing the viewer, watching. Exactly two people.",
   [MISG + "，伏在发光的机器前", "后面阴影里坐着一个穿橙色外套的瘦男人"], (2, 0), extra_not=[SPOIL, MAKEUP, NOSE], no_text=NO_LETTERS),
 P("5-29", [MG, "bayta"], "A dark library lit by one lamp. The emaciated old scientist grips the edge of the desk, eyes blazing with excitement, explaining; the young woman in the rust jacket leans in, listening closely. Exactly two people.",
   [MISG + "，眼睛发亮地讲着", BAYTA + "，专注地听"], (2, 0), no_text=NO_LETTERS),
 P("5-30", ["bayta"], "A quiet empty corridor of an old library. The young woman in the rust jacket sits alone on a bench, lost in thought, a small ray pistol resting on her lap under her hand, pointed at the floor. Exactly one person.",
   [BAYTA + "，独自坐着，神情沉重", "她手边有一把枪"], (1, 0)),
 P("5-31", [MG, "toran"], "A simple camp bed in a dark library. The emaciated old scientist lies in the bed under a blanket, his head raised from the pillow, mouth open to speak, eyes huge and bright; the young man in the brown leather jacket kneels beside the bed, desperate to hear. Exactly two people.",
   [MISG + "，躺在床上，睁大眼睛", TORAN + "，靠在床边"], (2, 0), extra_not=[NO_BLOOD], no_text=NO_LETTERS),
 P("5-32", ["bayta"], "Dramatic close-up of the young woman's face, deathly pale, tears in her eyes, half of her face bleached by a harsh white glare from one side, the other half in deep shadow; plain black background. Exactly one person.",
   [BAYTA + "，脸色苍白", "强烈的白光照亮她半边脸"], (1, 0), extra_not=[NO_BLOOD, "有光束或激光打在她头上"], no_text=NO_LETTERS),
 P("5-33a", ["bayta", "toran"], "Outdoors on an overcast day among old stone buildings. The young woman in the rust jacket stands with a tear on her cheek, speaking; the young man in the brown leather jacket stares at her in horror, mouth open. Exactly two people.",
   [BAYTA + "，流着泪", TORAN + "，神情惊恐"], (2, 0), no_text=NO_LETTERS),
 P("5-33b", ["bayta", CL], "Close-up of the woman, worried; far behind her the clown crouches against a wall.",
   [BAYTA + "，近景，神情沉重", "远处墙边蹲着一个穿橙色外套的瘦男人"], (2, 0), extra_not=[SPOIL], no_text=NO_LETTERS),
 P("5-34", [], "Low-angle waist-up portrait against a stormy sky: a scrawny, frail, bony man of thirty with narrow sloping shoulders, a long thin neck, sunken cheeks, a very large hooked nose seen in three-quarter view and short dark hair, in a faded orange tailcoat with purple patches, far too loose for him; brows lowered, narrowed piercing dark eyes fixed on the viewer, lips pressed together, cold and commanding like a king. Exactly one person.",
   ["一个瘦男人，橙色外套上有紫色补丁", "他神情镇定锐利、有威严"], (1, 0), extra_not=["他在笑或显得害怕", MAKEUP, NOSE], no_text=NO_LETTERS),
 P("5-35", [], "A grey spaceport alley: a small, very thin little boy with a hooked nose and short dark hair, in ragged clothes, stands alone in the foreground looking at the ground; a group of other children far behind him point and laugh.",
   ["一个瘦小的男孩独自站着，低着头", "后面一群孩子在嘲笑他"], extra_not=[NO_BLOOD, NOSE]),
 P("5-36a", [CL, "bayta"], "In a small spacecraft cabin the woman and the clown sit side by side; she smiles at him.",
   [CLOWN, BAYTA + "，微笑着"], (2, 0), extra_not=[SPOIL], no_text=NO_LETTERS),
 P("5-36b", [CL, "bayta"], "Among ruins the Mule stands upright and faces the woman, who looks him in the eye.",
   [CLOWN, BAYTA + "，直视着他"], (2, 0), no_text=NO_LETTERS),
 P("5-36c", ["bayta"], "An overcast wide landscape of ruined steel towers. In the foreground stands the young woman in the rust jacket, seen from behind; in the distance a very thin man in a loose orange coat with purple patches walks away, his back to her. Exactly two people.",
   ["一个穿橙色外套的瘦削男人，背影，正在走远", "一个穿铁锈色夹克的深色头发女人看着他"], (2, 0), extra_not=[MAKEUP], no_text=NO_LETTERS),
 P("5-36d", [], "A green pasture under a pale sky, three animals standing side by side, seen from the side, full bodies: on the left a tall brown horse, on the right a small grey donkey with long ears, and in the middle, a dark brown mule, with longer ears than the horse, larger than the donkey.",
   ["一匹马", "一头灰色的驴", "中间一头长耳朵的骡子"], (0, 0), extra_not=["动物有多余的腿或头"]),
 # ---- part 3: the Mule's search
 P("5-37", [MC], "The top room of a glittering palace at night, one whole wall transparent: the lanky thin ruler in black and deep crimson stands alone, small in the empty room, gazing at a sky full of stars. Exactly one person.",
   [MULE + "，独自一人", "巨大的窗外满是星星"], (1, 0)),
 P("5-38", [], "An office with a long table where six officers in identical black uniforms sit upright before untouched papers, staring ahead with blank, empty, dull faces.",
   ["几名穿黑军装的军官坐在桌前", "神情呆滞，两眼放空"], no_text=NO_LETTERS),
 P("5-39", ["channis", PM], "The bridge of a starship. The dashing young man with curly black hair in a plum jacket points cheerfully through the window at a small white icy planet; the tall stern officer in a black uniform looks at him with suspicion. Exactly two people.",
   [CHANNIS + "，笑着指向窗外", PRITM + "，神情怀疑", "窗外一颗白色的冰雪行星"], (2, 0), no_text=NO_LETTERS),
 P("5-40", [MC], "The doorway of a simple wooden farmhouse on a snowy night. A painfully thin man in a thick heavy grey coat and scarf steps in from the snow, snow on his shoulders, his eyes calm and piercing. Exactly one person.",
   ["一个裹着厚大衣的大鼻子瘦男人站在门口", "门外下着雪或积着雪"], (1, 0),
   desc={MC: "a painfully thin man with a narrow hollow-cheeked face, a large hooked aquiline nose, large brown eyes, short dark hair, wrapped in a thick heavy dark grey winter coat and scarf"}),
 P("5-41", [MC], "Inside a bare wooden farmhouse under a single hanging bulb. The painfully thin ruler in the black tunic stands upright on the left, brows lowered, staring down with cold intensity; in front of him a young man with curly black hair in a plum jacket with a grey fur collar kneels on the floor, eyes squeezed shut, both hands pressed to his temples in agony. Exactly two people.",
   [MULE + "，站着逼视对方", CHANNIS + "，跪着，神情痛苦，双手抱头"], (2, 0), extra_not=[NO_BLOOD, "年轻人在微笑"], no_text=NO_LETTERS),
 P("5-42", [], "A planet seen from space, its whole night side burning with wide red and orange fires; above it, small dark silhouettes of " + BLACK_SHIP + ".",
   ["太空里一颗行星，表面大片燃烧的红光"], (0, 0), should=["上空有黑色星舰"], extra_not=[NO_FACE, SEA]),
 P("5-43", [], "The open door of a wooden farmhouse at night, blinding white snow-light outside: in the doorway stands one tall slim robed figure, a pure black silhouette with no visible face. Exactly one person.",
   ["门口一个高瘦的人的黑色剪影", "门外是雪地的亮光"], (1, 0), extra_not=["看得清这个人的脸"]),
 P("5-44", [MC], "Inside a wooden farmhouse. In the foreground, seen from behind as a dark silhouette, a tall slim robed figure; facing him the lanky thin ruler in black and deep crimson, his confident expression breaking into fear. Exactly two people.",
   ["前景一个高瘦的人的背影", MULE + "，神情惊慌"], (2, 0)),
 P("5-45", [], "Close-up portrait inside a wooden farmhouse, warm soft lamplight: a very thin man of thirty-four with a full head of short dark hair, a gaunt hollow-cheeked face, a large hooked aquiline nose and gentle brown eyes, in a black high-collared tunic with crimson trim, looks up with a mild, peaceful, slightly puzzled expression. Exactly one person.",
   [MULE + "，神情茫然平静"], (1, 0), extra_not=["他秃顶", NOSE], no_text=NO_LETTERS),
 P("5-46", [MC], "A sunny palace garden. The painfully thin ruler in the black tunic sits peacefully on a bench among flowers, a faint contented smile, a small bird on the bench beside him. Exactly one person.",
   [MULE + "，安静地坐在花园长椅上", "阳光、花"], (1, 0), no_text=NO_LETTERS),
 # ---- part 3: Arkady
 P("5-47", [], "A city street at night under teal domes. In the foreground a man and a woman in plain coats hurry along and look back over their shoulders with frightened eyes; on the wall behind them loom tall dark human-shaped shadows.",
   ["夜里的城市街道", "行人神情害怕地回头看", "墙上有像人形的长影子"], no_text=NO_LETTERS),
 P("5-48", ["arkady"], "A girl's bedroom at night. The blonde fourteen-year-old girl in a cream tunic and long trousers sits at her desk and presses a small metal cone on a wire to her ear, connected to a little home-made box of coils and dials, grinning with excitement. Exactly one person.",
   [ARKADY + "，凑近桌上的一台小机器偷听"], (1, 0), extra_not=["桌上有笔记本电脑"], no_text=NO_LETTERS),
 P("5-49", ["munn", "arkady"], "The cabin of a small private spacecraft. The lanky nervous man in the tan cardigan jumps back in fright with both hands up; the blonde girl in a cream tunic peeks out of the open door of a luggage closet with an innocent smile. Exactly two people.",
   [MUNN + "，吓了一跳", ARKADY + "，从行李舱探出头来"], (2, 0)),
 P("5-50", ["callia", "arkady"], "A pink ornate dressing room. The slightly plump anxious woman in a long pink gown presses a handful of jewellery into the hands of the blonde teenage girl in a cream tunic and coat, urging her to leave. Exactly two people.",
   [CALLIA + "，把首饰塞给女孩", ARKADY], (2, 0)),
 P("5-51", [], "Extreme close-up filling the whole frame: only a woman's two bright blue eyes, her eyebrows and the bridge of her nose, light brown hair at the edges; the eyes are narrowed with cold, cruel triumph.",
   ["特写：一双蓝色的眼睛", "眼神冷酷"], no_text=NO_LETTERS, extra_not=["画面里另有一个完整的人"]),
 P("5-52", ["palver", "arkady"], "A crowded spaceport hall. The blonde teenage girl in a coat, frightened, has just bumped into the short stout old farmer, who steadies her by the shoulder with a kindly, surprised look. Uniformed police stand in the far background.",
   ["矮小敦实的老农夫，浓密的白发往后梳，和气地扶着女孩", ARKADY + "，神情害怕"], should=["远处有警察"], extra_not=["老人有红色圆球一样的鼻头"], no_text=NO_LETTERS, desc={"palver": "a short, stout elderly farmer with realistic adult anatomy, a round clean-shaven tanned face with even skin tone, thick white hair combed neatly straight back, wearing a simple brown farmer's coat, a plain shirt and boots"}),
 P("5-53", [], "A space battle in black starry space: pale cream and teal starships rush in from the left, firing bright beams at a disordered mass of matte-black starships on the right; glowing round explosions. All the starships are long spindle-shaped hulls, tapered at both ends, completely smooth, with nothing sticking out.",
   ["太空里两支舰队交战", "浅色星舰攻击黑色星舰"], (0, 0), extra_not=[NO_FACE, SEA]),
 P("5-54", ["arkady", "palver"], "A farmyard on a ruined metal world. The blonde teenage girl stands on tiptoe and whispers into the ear of the short stout old farmer, who listens with raised eyebrows. Exactly two people.",
   [ARKADY + "，在老人耳边说悄悄话", "矮小敦实的老农夫，浓密的白发往后梳"], (2, 0), extra_not=["老人有红色圆球一样的鼻头"], no_text=NO_LETTERS, desc={"palver": "a short, stout elderly farmer with realistic adult anatomy, a round clean-shaven tanned face with even skin tone, thick white hair combed neatly straight back, wearing a simple brown farmer's coat, a plain shirt and boots"}),
 P("5-55", [], "Black space with the round disc of the galaxy seen from directly above; along its outer edge runs one perfect thin glowing circle, and a single bright point travels along the circle leaving a light trail that comes back to where it began.",
   ["一个从正上方看的圆形星系", "外缘一圈发光的圆", "圆上有一个亮点"], (0, 0), extra_not=[NO_FACE]),
 P("5-56", ["darell"], "A comfortable living room at night. The grey-haired man in a dark green jacket stands on the left, grim, holding a small black cylinder; on the carpet in front of him lies a young man with curly brown hair in a slate-blue jacket, clutching his head with both hands and screaming in pain. Exactly two people.",
   [DARELL + "，手里拿着一个黑色小圆柱体", ANTHOR + "，倒在地上，双手抱头"], (2, 0), extra_not=[NO_BLOOD], no_text=NO_LETTERS),
 P("5-57", [], "Night in a city street: a long line of ordinary-looking men and women in plain clothes walk away between guards in teal uniforms, seen from behind, heads held high.",
   ["一长队穿便服的人，背影", "两边有押送的警卫"], extra_not=[NO_BLOOD], no_text=NO_LETTERS),
 P("5-58", ["darell", "arkady"], "A laboratory with a quiet brain-scan machine. The grey-haired father in a dark green jacket hugs his blonde teenage daughter in a cream tunic tightly, eyes closed in relief; she smiles against his shoulder. Exactly two people.",
   [DARELL + "，紧紧抱着女儿", ARKADY], (2, 0)),
 P("5-59", [], "A plain dim study with one tall window full of stars. In the foreground the tall back of a high-backed chair, and above it only the back of a dark hood; the person sitting in it faces away from the viewer. Beyond the chair, a young student in a grey robe stands facing it, listening. Exactly two people.",
   ["高背椅上坐着一个戴深色兜帽的人，背对画面", "一个年轻的弟子站着听"], (2, 0), extra_not=["看得见戴兜帽的人的脸或胡子"]),
 P("5-60", [], "A simple nursery at dawn: a sleeping baby wrapped in a white blanket in a cradle, a faint soft violet glow around it; through the window, broken steel towers of a ruined metal city. Nobody else is there.",
   ["摇篮里一个熟睡的婴儿", "窗外是金属废墟"], should=["婴儿周围有淡淡的光"]),
 P("5-61", [], "One wide view of a far-future planet-wide metal city, split by time. The left half in its glory: an endless landscape of huge overlapping golden metal domes and smooth rounded towers joined by sky bridges, covering everything to the horizon, small streamlined flying vehicles gliding above. The right half is the same landscape long after its fall: broken cracked domes, torn steel ribs and stumps of towers, overgrown with green fields. In the centre, between the two halves, one intact low round building of pale metal with tall glass windows glows warmly.",
   ["左边是辉煌的金色未来城市，右边是它的废墟和绿地", "中间一座完好的、亮着灯的建筑"], (0, 0), extra_not=[NO_FACE, "像现代地球的摩天大楼城市（方形高楼）"]),
 P("5-62", ["palver"], "A dim study. The short, stout, round-bellied old man with a round face and thick white hair combed back stands at a tall window full of brilliant stars, facing the viewer, a wise, calm, knowing smile. Exactly one person.",
   ["矮小敦实的老人，圆脸，浓密的白发往后梳", "他站在窗前，窗外满是星星"], (1, 0), should=["他带着淡淡的微笑"], no_text=NO_LETTERS,
   desc={"palver": "a short, stout elderly man with a round belly, a round face with pink cheeks and a small ordinary nose, clean-shaven, thick white hair combed neatly straight back, shrewd calm eyes, wearing a long plain dark robe with the hood down"}),
 # ---- end hook
 P("5-63", [SO, "wanda:adult"], "A quiet empty university office. The old white-haired man in a wheelchair holds the hand of a composed young woman with light brown hair in a grey travelling cloak, saying goodbye. A small black cube glows on the desk. Exactly two people.",
   [SELDON_O, "一个浅棕色头发的年轻女人，握着他的手"], (2, 0)),
 P("5-64", ["arkady"], "A writer's sunny study. A grown woman of about thirty with wavy blonde hair in an elegant cream blouse writes at a desk; on the desk stands a small framed portrait of a young woman with chin-length straight dark hair. Exactly one living person.",
   ["一个金发的成年女人在桌前写作", "桌上一个相框，里面是深色直发的年轻女人"], no_text=NO_LETTERS,
   desc={"arkady": "a confident woman of about thirty with wavy blonde hair, lively eyes, wearing an elegant cream blouse and rust-coloured skirt"}),
 P("5-65", [], "Plain black background with three thin horizontal glowing lines, one above another: the top line is white and unbroken; the middle line is orange and broken, with a wide empty gap in its centre; the bottom line is blue, with a gap in its centre joined by a small glowing violet arch.",
   ["黑色背景上三条横向的光线"], (0, 0), should=["中间一条断开", "下面一条的断口被紫光接上"], extra_not=[NO_FACE]),
 P("5-66", [], "View from low orbit: the curved horizon of a lush world fills the lower half of the picture, an endless carpet of emerald forest with winding rivers and small round turquoise lakes, a soft pale green glow along the edge of its air; above it, black space full of stars.",
   ["从太空俯瞰一颗绿色星球的弧形地平线"], (0, 0), extra_not=[NO_FACE, "星球上能认出地球的大陆（非洲、美洲等）"]),
 P("5-67", [], TIMELINE + ".", ["一条横贯画面的刻度轴（等距的刻度线）", "发光的游标在最右端"], (0, 0), extra_not=["刻度上有数字", NO_FACE]),
]

ids = [p["id"] for p in panels]
assert len(ids) == len(set(ids))
script_ids = set(NAR)
covered = set(ids)
assert covered == script_ids, (sorted(script_ids - covered), sorted(covered - script_ids))
import sys; sys.path.insert(0, ROOT + "panels/foundation")
import refs   # noqa: E402  reference-image instructions; they replace the text-only prompt of these panels
refs.apply(panels, refs.EP5)
spec = {"size": [1344, 768], "panels": panels}
json.dump(spec, open(ROOT + "panels/foundation/ep5.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(panels), "panels")
