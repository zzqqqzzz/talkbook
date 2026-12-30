#!/usr/bin/env python3
# Builds panels/foundation/ep6.json: all EP6 panels in script order (scripts/foundation-ep6-galactic-spirit.md, §8 picture table).
# T() = scenery / symbol drawn from text. R() = drawn from baseline images (user rule: the text gives only action, expression,
# position, composition -- never looks or clothes). OLD() = a finished panel of an earlier episode, copied as it is.
# 6-01 .. 6-03 must not give away Daneel: only a black silhouette from behind.
import json, re

ROOT = "/Volumes/work/workspace/talkbook/"
ep1 = {p["id"]: p for p in json.load(open(ROOT + "panels/foundation/ep1.json", encoding="utf-8"))["panels"]}
COMMON = ep1["1-18"]["checks"]["must_not"][:4]
NO_FACE = "画面前景有大的人物、人脸或半身像（这一格不该有具体人物）"
NO_ROBOT = "画面里出现机器人或金属人"
DUP = "同一个具名人物在画面里出现两次（例如一个在前景、一个在远处）"
OLDTIME = "有电线杆、烟囱、砖房、街灯或带轮子的老式汽车"
SEA = "飞船像海上的船（有平甲板、烟囱、桅杆），或像飞机（有机翼、尾翼）"

txt = open(ROOT + "scripts/foundation-ep6-galactic-spirit.md", encoding="utf-8").read().split("## 7.")[0]
txt = re.sub(r"^>.*$", "", txt, flags=re.M)
txt = re.sub(r"（[^）]*）", "", txt).replace("**", "")
parts = re.split(r"〔(6-\d+[a-z]?)〕", txt)
NAR = {parts[i]: re.sub(r"\s+", "", re.sub(r"^#.*$|^---$", "", parts[i + 1], flags=re.M)) for i in range(1, len(parts), 2)}

# one-glance checklist wording
TRE = "崔维兹：黑发男人，米白色高领上衣，腰系很宽的锈红色腰带"
PEL = "裴洛拉特：白发、长脸的男人，赭褐色开衫"
BLI = "宝绮思：及肩黑发的年轻女人，绿色长衣"
BRA = "布拉诺：灰发往后梳的年长女人，灰色外套"
GEN = "坚迪柏：黑短发的瘦男人，深灰色长袍"
NOV = "诺微：黑发盘在脑后的年轻农妇，锈红色上衣"
DOM = "杜姆：瘦高的老人，灰白长发，灰色长袍"
DAN = "丹尼尔：红铜色短发的高大男人，米白色长袍"
FAL = "菲龙：棕色长发的孩子，米白色长袍"
BAN = "班德：银色头发，紫色长袍"
HIR = "广子：黑色长直发的年轻女人，红花图案长裙"
TWO, ONE = " Exactly two people.", " Exactly one person."
LIKE = " Each person keeps exactly the face, hair and costume of their image."
HALL = "In the hall of image 1. "

panels = []


def add(pid, must, count, extra, robots, **kw):
    ck = {"narration": NAR[pid]}
    if count is not None:
        ck["count"] = {"humans": count}
    ck["must"] = must
    ck["must_not"] = list(COMMON) + ([] if robots else [NO_ROBOT]) + [DUP] + (extra or [])
    panels.append(dict({"id": pid, "refs": [], "scene": "", "checks": ck}, **kw))


def T(pid, scene, must, count=0, extra=None, robots=False):
    add(pid, must, count, ([NO_FACE] if count == 0 else []) + (extra or []), robots, scene=scene)


def R(pid, imgs, edit, must, count=None, extra=None, robots=False):
    assert len(imgs) <= 3, pid
    add(pid, must, count, extra, robots, imgs=imgs, edit=edit)


def OLD(pid, src, must):
    add(pid, must, None, None, True, reuse="panels/foundation/%s.png" % src)


def PIL(pid, must, how="程序绘制"):      # draw_ep6.py (geometry) or comp_ep6.py (put together from baseline drawings)
    add(pid, must, None, None, True, reuse="studio/panel-candidates/foundation/ep6/%s.pil.png" % pid, note=how + "（%s）" % ("draw_ep6.py" if how == "程序绘制" else "comp_ep6.py，定型图出的分层"))


TIMELINE = ("A very long glowing horizontal timeline bar stretching across a starry deep-space background, with evenly spaced "
            "plain tick marks from the far left to the far right; a single small bright marker sits at the very far right end of the bar")

# ---- cold open
T("6-01", "A geological cut-away diagram-like view of the Moon, one single picture: a thin strip of black starry sky at the very top, under it the flat grey cratered surface line, and below it solid dark grey rock in thick horizontal layers filling the whole rest of the picture; deep in the middle of the solid rock, completely enclosed, one tiny domed room glows with warm golden light.",
  ["上方是灰色的月球地表和黑色星空", "下方厚厚的岩层深处有一点暖光"], 0, ["看上去是在山洞里面往外看，而不是岩层的剖面"])
R("6-02", ["moonhouse"], "The same hall as image 1, empty, seen from a different camera position: from low beside the round table, looking diagonally past the curved cream seats toward the tall oval window. Quiet evening light, long soft shadows, nobody there.",
  ["空无一人的未来宅邸大厅", "圆桌、弧形座椅、椭圆形高窗"], 0, [NO_FACE])
R("6-03", ["moonhouse:gate"], "The same tunnel as image 1. In the middle foreground stands one tall man in a long robe, seen from behind, a completely black silhouette, no face and no colours visible, looking toward the round opening, where blinding white light floods in." + ONE,
  ["一个高大的黑色背影站在圆形门口", "门外是强光"], 1, ["能看清背影人物的脸、发色或衣服颜色"])
T("6-04", TIMELINE + ". One single picture, nothing but black space, tiny stars and the bar.", ["一条横贯画面的刻度轴（等距的刻度线）", "发光的游标在最右端"], 0, ["刻度上有数字", "画面被分成上下两格，或有地面、山丘"])
# ---- part 1
R("6-05", ["comp", "vault:seldon"], "Keep image 1 exactly the same: same woman in front, same audience, same hall, same glass room. Add only one thing: inside the glass room, behind the glass, sits the old man in the wheelchair of image 2 with the book on his knees.",
  ["玻璃室里坐着轮椅上的老人", "座位上坐着听众", BRA])
R("6-06", ["terminus", "trevize"], "On the right, large, seen from the waist up, the man from image 2 stands on a wide pale stone terrace, turned three-quarters toward us, frowning in doubt, looking out over the city of image 1 in bright sunlight, which fills the left of the picture." + LIKE + ONE,
  [TRE + "，神情怀疑", "背后是未来城市"], 1, [OLDTIME])
R("6-07", ["comp"], "Keep image 1 exactly the same: same standing man in front, same hall, same long curved desk, same faces of the seated people. Change only the clothes of the seated people: they all wear plain high-collared robes in teal and cream, no suits, no ties. They look shocked.",
  [TRE + "，站着慷慨陈词", "一排排坐着的议员"], None, ["近处的议员长得一模一样"])
R("6-08", ["comp", "terminus"], "Keep image 1 exactly the same: same man and woman, same faces, clothes, poses, sofas and table. Change two things: through the wide window the towers and big floating domes of image 2 glow in the dark night, instead of the skyscrapers; and the standing lamp on the left is gone, soft light strips in the ceiling light the room.",
  [TRE, BRA, "两人对坐，窗外是夜晚的未来城市"], 2, [OLDTIME, "窗外像现代地球的摩天大楼城市"])
R("6-09", ["branno", "terminus", "branno:main:head"], "Night. Inside the smooth cabin of a wheelless hovering ground car, the woman from image 1 and image 3 sits alone by a wide side window, seen from the chest up, turned three-quarters, calm and calculating, looking out. Outside the window the towers of image 2 glow in the dark. She keeps exactly the face with all its lines, the hair and the grey costume." + ONE,
  [BRA + "，望着窗外", "窗外是夜晚的未来城市"], 1, ["她看上去不到五十岁"])
R("6-10", ["comp"], "Keep image 1 exactly the same: same two men, same cockpit. Change only the console: the two glowing handprint symbols on it are gone, the top is plain; the man's two palms rest flat on the console and a soft cyan light glows on the console top under and around his hands." + TWO,
  [TRE + "，双手放在台面发光的手印上", PEL], 2)
R("6-11", ["gendibal", "shandess"], "A dark round study without windows. The whole back wall glows with fine flowing curves, dots and branching lines of white and red light. The young man from image 1 stands on the left pointing at the wall, intense; the old man from image 2 stands on the right, leaning on a chair, worried." + LIKE + TWO,
  [GEN + "，指着墙", "穿深色长袍的老人，稀疏白发", "墙上有发光的曲线或光点"], 2)
T("6-12", "Dark deep space with stars. A long thin glowing golden line of light crosses the upper half of the picture from the left edge to the right edge. From the bottom edge of the picture rises one gigantic ghostly open hand of pale blue mist, seen from the front, fingers spread upward, fingertips just touching the golden line from below, stars visible through the mist.",
  ["一条横贯画面的金色光线", "一只巨大的、雾一样的手从下面托着它"], None, ["光线和手臂连成一体，或手把光线攥住"])
R("6-13", ["comp:-s1a", "gendibal"], "Keep image 1 exactly the same. Only add one person: the man from image 2 stands on the far left behind the chair of the sleeping woman, looking across at the others, serious. He keeps exactly the face, hair and costume of image 2.",
  [NOV + "，闭着眼靠在椅背上", GEN, "桌边的老人们神色震惊"])
R("6-14", ["compor"], "Inside the tiny cream-coloured cabin of a small spacecraft, the man from image 1 sits alone at a console, seen from the chest up, speaking quietly toward a small glowing screen, his face lit from below, a sly look. Behind him a round window shows black space with a distant formation of many tiny points of light. He keeps exactly the face, hair and costume of image 1." + ONE,
  ["康普：金色长发的男人，浅灰蓝色上衣", "舷窗外是太空"], 1)
R("6-15", ["farstar"], "One single continuous view of black starry space. In the left half the spacecraft of image 1, exactly that smooth hull, small. In the right half a whole old space station floats, seen complete from outside at a distance: a rough grey metal ring with a hub and blocky modules. A faint pale beam of light runs from the station to the spacecraft. Along the bottom edge of the whole picture lies the wide curved horizon of a lush green planet with blue seas and white clouds.",
  ["米白色水滴形的小飞船", "一座太空站", "下方是绿色行星的弧形地平线"], 0, [NO_FACE, SEA])
R("6-16", ["gaia", "bliss"], "The meadow of image 1. The woman from image 2 stands in the middle, seen from the knees up, arms opened wide to the land, smiling warmly at the viewer; in the grass at her feet sits one small brown rabbit. She keeps exactly the face, hair and costume of image 2." + ONE,
  [BLI + "，张开双臂", "草地里一只兔子", "果树和海岸"], 1)
R("6-17", ["dom", "trevize", "pelorat"], "Inside a low round organic house with smooth earthen walls and a round window full of green leaves. The old man from image 1 sits behind a small round table, facing us, one hand raised, telling a story, calm. In front the man from image 2 on the left and the man from image 3 on the right sit listening, seen from behind and in profile." + LIKE + " Exactly three people.",
  [DOM + "，在讲述", TRE, PEL], 3)
R("6-18", ["mule:conqueror", "gaia"], "A lonely picture: the thin man from image 1, seen from behind, small, walks away alone out of the edge of a deep green forest onto the empty meadow of image 2 toward a grey sky, a long shadow behind him. His face is not visible." + ONE,
  ["一个瘦削的黑衣男人的背影，独自走开", "旁边是森林"], 1, ["看得见他的脸"])
T("6-19", "Endless black space filled with many spiral galaxies like pale transparent grey glass discs, floating in rows into the distance, all of them dim and colourless; only one of them in the centre shines brightly in warm gold.",
  ["许多暗淡、半透明的星系", "只有一个明亮发光"])
T("6-20", "View from low orbit: the curved horizon of a lush world fills the lower two thirds of the picture, an endless carpet of emerald forest, small round turquoise seas and swirling white clouds flowing into one another like one single living creature; hair-thin glowing pale green threads run through forest, water and clouds; a soft green glow along the edge of the air; above it, black space full of stars.",
  ["绿色星球的弧形地平线，森林、海和云连成一片", "淡淡的绿光"], 0, ["星球上能认出地球的大陆（非洲、美洲等）"])
R("6-21", ["comp"], "Keep image 1 exactly the same: same camera, same background, same people, same poses. Remove only the small fins at the tail of the dark grey spacecraft on the right: its hull is completely smooth there.",
  ["太空中三艘飞船", "其中一艘是米白色水滴形的小飞船"], 0, [NO_FACE, SEA])
R("6-22", ["novi", "gendibal"], "Inside a plain grey spacecraft cabin. The woman from image 1 stands in the centre, upright, seen from the knees up, facing the viewer, completely calm and serene, a soft pale light around her. Behind her on the right the man from image 2 recoils, eyes wide, stunned." + LIKE + TWO,
  [NOV + "，神情平静", GEN + "，神情惊愕"], 2)
R("6-23", ["comp", "comp:-ship"], "Keep the woman and the bridge of image 1 exactly the same. Change only what is outside the big window: remove all the ships with wings; instead black starry space with nine large identical starships in perfect straight rows, each one exactly like the smooth teal spindle of image 2, no wings, no fins, with wide empty space between them.",
  [BRA, "背后窗外是整齐的舰队"], 1, [SEA])
R("6-24", ["gendibal"], "The man from image 1 stands alone in darkness on the upper part of the picture, looking down, cold and confident, lit from below. Under his feet spreads a vast glowing net of thin blue threads, and at every knot of the net stands one tiny human figure, thousands of them into the distance. He keeps exactly the face, hair and costume of image 1.",
  [GEN + "，低头俯视", "脚下是一张由许多小人组成的发光的网"])
T("6-25", "The whole spiral galaxy seen against black space: a glowing warm golden core, wide arms of countless stars in soft green and gold light; thousands of straight hair-thin pale green threads of light join the stars to one another into one single fine shining web. Empty dark space at the upper left.",
  ["一整个旋涡星系", "星星之间有发光的细线相连"], 0, ["像血管、珊瑚或肉块的红色东西"])
R("6-26", ["comp:-s1b", "bliss"], "Keep image 1 the same: same cockpit, same two men. Only add one person: the woman from image 2 stands at the right edge, a little behind the man in the cream tunic, seen from the waist up, looking at him, waiting. She keeps exactly the face, hair and costume of image 2. Exactly three people.",
  [TRE + "，在中间，神情凝重", PEL + "，看着他", BLI + "，看着他"], 3)
R("6-27a", ["trevize"], "Close-up from above of a smooth slanted cream console under a window of stars. Two hands of one man, the man from image 1, seen only from the forearms down in his long sleeves, lie flat side by side on the console, palms down, fingers spread; bright cyan-white light glows under both hands and streams out between the fingers. No face, no body, only two forearms and two hands.",
  ["两只手按在发光的台面上", "光从指间漫开"], None, ["有第三只手", "手指数目明显不对"])
R("6-27b", ["comp"], "Keep image 1 exactly the same: same camera, same background, same people, same poses. Change only the sky: the three rockets are gone; instead three tiny bright white points of light high up in the sky fly apart in three different directions, one to the left, one straight up, one to the right, each with a hair-thin white trail.",
  [PEL, BLI, "天上有飞船远去的光迹"], 2)
# ---- part 2
R("6-28", ["gaia", "trevize"], "On the sea shore of image 1 at sunset. The man from image 2 sits alone on the grass, knees drawn up, seen in full, chin on his hand, frowning, brooding. He keeps exactly the face, hair and costume of image 2." + ONE,
  [TRE + "，独自坐着皱眉", "海边"], 1)
T("6-29", "A far-future archive hall: a long row of tall smooth pale metal shelves with many compartments, every compartment completely empty and bare, dust in the pale light, the shelves running away into the shadows.",
  ["长长一排空的架子，上面什么都没有"])
R("6-30", ["comp:-s1a", "trevize", "pelorat"], "Keep image 1 the same: same room, same sphere with three orange points, same small man in the grey coat pointing at it. Add two people standing on the left of the desk, looking up at the sphere: the man from image 2 and beside him the man from image 3." + LIKE + " Exactly three people.",
  ["矮小的老人，深灰色大衣，指着星图", TRE, PEL, "星图上有三个亮点"], 3)
T("6-31", "The ruins of a far-future city on a deserted planet: cracked white domes and broken smooth white towers, overgrown with tall wild grass and vines, under a pale windy sky; far away in the grass a pack of dogs runs.",
  ["废弃的未来建筑，长满荒草", "远处有一群狗"], 0, [OLDTIME])
R("6-32", ["comp"], "Keep image 1 exactly the same: same camera, same background, same people, same poses. Remove only the collars of the dogs: the fur of their necks is continuous. The dogs are wild.",
  [TRE + "，在树上", "树下一群大狗"], 1)
R("6-33", ["solaria", "jemby"], "The same estate as image 1, seen from lower down along the path. Six slim copper robots, all like the robot of image 2, work far apart from each other among the orchards and golden fields. No human anywhere.",
  ["广阔整齐的果园和田地", "几个铜色机器人"], 0, None, True)
R("6-34", ["comp:-s1a", "solaria:hall"], "Keep the person of image 1 exactly the same: same profile, same face, hair, robe and pose. Add on the head, on the bare skin directly behind the ear, one smooth rounded bump of flesh in skin colour, the size of a hen egg. Replace the plain wall behind with the hall of image 2, all its golden light bands blazing brightly." + ONE,
  [BAN, "地下大厅，灯光明亮"], 1, ["戴着耳罩或耳机"])
R("6-35", ["solaria:hall", "bander", "bliss"], "The hall of image 1, dim. The person from image 2 lies motionless on the floor on the left, eyes closed. On the right the woman from image 3 kneels beside, her face buried in both hands, weeping." + LIKE + TWO,
  [BAN + "，倒在地上", BLI + "，跪着，双手掩面"], 2, ["画面里有血"])
R("6-36", ["comp"], "Keep image 1 exactly the same: same hall, same seven robots in the same places. Change only the light: every yellow light band on the walls is switched off and dark grey, the red openings are black, the whole hall lies in deep blue-black darkness, only a faint cold bluish gleam on the edges of the robots.",
  ["很暗的大厅", "一排停住不动的铜色机器人"], 0, None, True)
R("6-37", ["comp", "fallom:main:head"], "Keep the child and the copper robot of image 1 in the same poses: the child clings to the robot, the robot stands motionless with dark eyes. The child has exactly the face of the child from image 2, crying, tears on the cheeks. Remove the burning torch from the wall: the wall is smooth and bare. The only light is one round white beam of a flashlight that falls on both of them from the left edge of the picture; the corridor behind them is pitch dark.",
  [FAL + "，抱着机器人哭", "一个铜色机器人一动不动", "周围很暗，一束光照着"], 1, None, True)
R("6-38", ["comp:-s1a", "bliss", "fallom"], "Keep image 1 exactly the same: same field, same spacecraft with the open hatch, same robots far behind. Add in the left foreground, large, the woman from image 2 running to the right toward the hatch, determined, carrying in her arms the child from image 3, who clings to her neck." + LIKE,
  [BLI + "，抱着孩子奔跑", FAL, "米白色水滴形飞船"], 2, None, True)
R("6-39", ["comp", "trevize"], "Keep image 1 exactly the same: same camera, same background, same people, same poses. Change only the clothes of the man in the doorway: he wears exactly the costume of image 2, no scarf, nothing around the neck; arms folded, frowning, looking at the child.",
  [FAL + "，坐着，手里没有东西", TRE + "，在门口皱眉"], 2)
R("6-40", ["comp", "pelorat:main:head"], "Keep image 1 exactly the same: same camera, same background, same people, same poses. Change two things: the man on the right in the space suit has exactly the face and hair of the man from image 2; and the wall is covered with many rows of worn, blurred, half-erased scratches and small pits, no letters, no triangles.",
  ["两个穿太空衣的人", "灯光照着一面刻满痕迹的巨大石墙"], 2)
PIL("6-41", ["五十个光点围成一个球", "球的中心有一个亮点"])
R("6-42a", ["hiroko", "fallom"], "Night, inside a small simple round hut. On the left the woman from image 1 pushes aside a woven curtain in the doorway, the dark starry sky behind her, tears in her eyes, one hand raised in urgent warning. On the right the child from image 2 stands holding a slim flute, looking at her." + LIKE + TWO,
  [HIR + "，掀开门帘，含着泪", FAL + "，拿着笛子"], 2, [OLDTIME])
R("6-42b", ["comp:-a1", "bliss"], "Keep image 1 exactly the same: same camera, same background, same man, same pose. Add only one person: the woman from image 2 stands behind his chair, eyes closed in concentration, one hand resting on his shoulder.",
  [TRE + "，坐在驾驶座上", BLI + "，手按在他肩上"], 2)      # the man added first: studio/baseline/comp/ep6/6-42b-a1
PIL("6-43", ["太空中两弯细细的月牙，一大一小"])
PIL("6-44", ["一个巨大的黑色圆盘", "边缘一圈橙色的光"])
R("6-45", ["comp", "trevize"], "Keep image 1 exactly the same: same camera, same background, same people, same poses. Change only the clothes of the standing man: he wears exactly the costume of the man from image 2, with the wide sash around the waist, and has exactly his face and hair; still stunned, mouth open. The child holds both hands flat on the two glowing handprints of the console.",
  [FAL + "，手放在台面上", TRE + "，愣住", "窗里是布满环形山的灰色月球"], 2)
# ---- part 3
R("6-46", ["comp"], "Keep image 1 exactly the same: same camera, same background, same people, same poses. Remove only the round grey ball in the sky outside the window: there is only the black starry sky above the grey cratered ground.",
  [BLI + "，侧耳倾听", TRE, "窗外是月球表面"], 2)
R("6-47", ["farstar"], "The surface of the Moon under a black starry sky: a tall sheer grey cliff has opened a huge round gate, warm white light pours out of it. The spacecraft of image 1, exactly that smooth hull, small, glides toward the gate just above the grey dust.",
  ["灰色月面上的峭壁，开着一道发光的门", "米白色水滴形飞船"], 0, [NO_FACE, SEA])
R("6-48", ["moonhouse:gate", "daneel:ancient", "daneel:ancient:head"], "The tunnel of image 1. In the centre the man from image 2 and image 3 stands upright, facing the viewer, seen from the knees up, arms at his sides, grave and calm, a faint weariness in his eyes. The white mansion is behind him. He keeps exactly the face, hair and costume." + ONE,
  [DAN + "，正面站立", "身后是隧道和白色宅邸"], 1)
R("6-49", ["comp", "daneel:ancient:head"], "Keep image 1 exactly the same: same camera, same background, same people, same poses. Change only the head of the man: exactly the face and the hair of the man from image 2, with his hair colour, calm and kind, looking down at the child, whose both arms are around his neck.",
  [DAN, FAL + "，搂住他的脖子"], 2)
R("6-50", ["daneel:ancient:head", "moonhouse:gate"], "Dramatic close-up of the man from image 1: his face fills the height of the picture, from the hair to the chin, slightly left of the centre, looking straight at the viewer, perfectly calm, a trace of weariness and kindness, white light from the right, soft shadow on the left half of the face. Behind him, blurred, the white light and the rock of the tunnel of image 2. Same hair colour, natural." + ONE,
  ["红铜色短发的男人，脸部近景"], 1)
OLD("6-51", "ep3/3-19", ["公园里几个人对峙"])
OLD("6-52", "ep3/3-41", ["首相在讲台后"])
OLD("6-53", "ep3/3-60", ["追悼会人群中的背影"])
R("6-54", ["daneel:hummin", "seldon:young", "gaia"], "The man from image 1 sits on the left and the man from image 2 on the right, facing each other across a small table in a dim room, seen from the chest up, talking quietly. In the darkness above and between them floats a large glowing green planet made of the forests, coast and sea of image 3, like a vision." + LIKE + TWO,
  ["两个男人对坐", "中间上方浮着一颗绿色的星球"], 2)
OLD("6-55", "ep2/2-54", ["丹尼尔独自站在银河前"])
OLD("6-56", "ep1/1-55", ["丹尼尔正面站立"])
R("6-57a", ["comp:-s3b", "baley"], "Keep image 1 exactly the same: same hall, same five people, same faces, same costumes. Add only one thing: on the pale curved wall to the left of the oval window, a large soft faint grey shadow of the head and shoulders of the man from image 2 in profile, only a flat shadow on the wall, no face details.",
  [DAN + "，在讲述", TRE, PEL, BLI, FAL], 5)      # people added in steps: studio/baseline/comp/ep6/6-57a-s1b, -s2b, -s3b
R("6-57b", ["comp"], "Keep image 1 exactly the same: same camera, same background, same people, same poses. Remove only the black object on the floor at his feet: there is a long soft plain shadow on the floor instead.",
  ["丹尼尔独自站在高窗前的侧影"], 1)
T("6-58", "Dark space. Two long paths of light start from one bright point at the bottom centre and run side by side, parting, into the distance: the left path is soft living green like leaves and vines; the right path is made of thousands of tiny regular cold blue dots of light in neat rows.",
  ["两条光路", "一条是绿色的", "另一条由蓝色光点组成"])
R("6-59", ["moonhouse", "trevize", "daneel:ancient"], HALL + "The man from image 2 stands on the left and the man from image 3 on the right, facing each other in profile, seen from the knees up, the oval window between them. One is tense, the other calm." + LIKE + TWO,
  [TRE, DAN, "两人相对而立"], 2)
T("6-60", "A dark shelf in a dark room with exactly six fist-sized solid balls of dull silvery platinum metal in one row, covered with fine engraved circuit grooves, machine parts, no glass: the first five balls are completely dark, tarnished and dead; only the sixth, at the right end, has a weak, fading amber glow in its grooves.",
  ["一排金属球体", "只有最右边一个发着微弱的光"], 0, ["像人脑的沟回，或装在玻璃罩里的脑子"])
R("6-61", ["moonhouse", "daneel:ancient", "fallom"], HALL + "The man from image 2 stands with lowered eyes, tired, one hand resting gently on the top of the head of the child from image 3, who stands close at his side, looking up trustingly. Seen from the knees up." + LIKE + TWO,
  [DAN + "，手放在孩子头上", FAL], 2)
R("6-62", ["moonhouse", "pelorat", "daneel:ancient"], HALL + "The man from image 2 on the left takes a step forward, one hand on his own chest, eager, offering himself. The man from image 3 on the right gently shakes his head, one palm raised in refusal. Seen from the knees up." + LIKE + TWO,
  [PEL + "，上前一步", DAN + "，拒绝"], 2)
R("6-63", ["moonhouse", "bliss", "fallom"], HALL + "In front the woman from image 2 kneels on the floor, her face turned to us, tears running down her cheeks, and holds the child from image 3 in her arms; the child, seen from behind and in profile, hugs her, calm, not crying. Seen large." + LIKE + TWO,
  [BLI + "，跪着抱住孩子，流泪", FAL], 2)
R("6-64", ["comp"], "Keep image 1 exactly the same: same camera, same background, same people, same poses. Change only the look on his face: the frown is gone, the forehead is smooth, the eyes are clear and open, looking up into the distance, a very slight smile: calm certainty, he has understood.",
  [TRE + "，神情豁然"], 1)
T("6-65", "Black space: in the lower left foreground the glowing edge of one golden spiral galaxy; beyond it, endless darkness filled with hundreds of other distant galaxies of many shapes and colours, cold and strange.",
  ["前景是一个星系的一部分", "远处无数别的星系"])
# ---- end
R("6-68", ["moonhouse", "trevize"], HALL + "The man from image 2 stands in front, seen from the waist up from slightly below, head tilted back, looking up at the high ceiling as if he could see through the rock to the stars, hopeful, speaking." + ONE,
  [TRE + "，仰头往上看"], 1)
PIL("6-69", [TRE + "，侧面，在前景", DAN, FAL + "，望着他"], "合成")
PIL("6-70", ["一双深色眼睛的特写"], "合成")
R("6-66", ["comp"], "Keep the three horizontal lines of light of image 1 exactly the same: the white one, the broken orange one, the blue one with the violet arch. The background is plain black everywhere. Add only a fourth line at the very bottom: a long, wide, calm band of soft green light, broader and brighter than the others, that curves up slightly at both ends as if it carries the other three.",
  ["黑色背景上三条横向的光线", "最下面第四道绿色的光"], 0, [NO_FACE])
T("6-67", TIMELINE + ". The whole bar is lit in warm gold from one end to the other.", ["一条横贯画面的刻度轴（等距的刻度线）", "发光的游标在最右端"], 0, ["刻度上有数字"])
R("6-71", ["moonhouse", "daneel:ancient"], HALL + "The man from image 2 stands in front of the oval window, seen close from the chest up, facing us, looking calmly at the viewer; quiet, gentle, a little tired. The hall behind him is soft and dim." + ONE,
  [DAN + "，近景，正面"], 1)
ids = [p["id"] for p in panels]
assert len(ids) == len(set(ids))
assert set(ids) == set(NAR), (sorted(set(NAR) - set(ids)), sorted(set(ids) - set(NAR)))
json.dump({"size": [1344, 768], "panels": panels}, open(ROOT + "panels/foundation/ep6.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(panels), "panels")
