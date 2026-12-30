#!/usr/bin/env python3
# Builds panels/foundation/ep1.json: all EP1 panels in script order; keeps the 6 pilot panels as they are.
import json, re

ROOT = "/Volumes/work/workspace/talkbook/"
sp = ROOT + "panels/foundation/ep1.json"
spec = json.load(open(sp, encoding="utf-8"))
pilot = {p["id"]: p for p in spec["panels"]}
COMMON = pilot["1-18"]["checks"]["must_not"][:4]
NO_TEXT = COMMON[2]

# --- narration per marker, from the script ---
txt = open(ROOT + "scripts/foundation-ep1-who-is-human.md", encoding="utf-8").read().split("## 7.")[0]
txt = re.sub(r"^>.*$", "", txt, flags=re.M)
txt = re.sub(r"（[^）]*）", "", txt).replace("**", "")
parts = re.split(r"〔(1-\d+)〕", txt)
NAR = {}
for i in range(1, len(parts), 2):
    body = re.sub(r"^#.*$|^---$", "", parts[i + 1], flags=re.M)
    NAR[parts[i]] = re.sub(r"\s+", "", body).replace("下一集：", "｜下一集：")


def cut(pid, a, b=None):
    """narration of pid from substring a (inclusive) up to b (exclusive)"""
    s = NAR[pid]
    i = s.index(a) if a else 0
    j = s.index(b) if b else len(s)
    return s[i:j]


# --- looks, checks ---
ROBBIE = "机器人小机：大型镀铬机器人，带圆角的小方盒脑袋，红色发光的眼睛"
GLORIA = "小女孩葛洛莉雅：约八岁，黑色头发，红色连衣裙"
SPEEDY = "机器人速必敌：光滑的灰橙色新型机器人，金属面板脸（没有人的五官）"
HERBIE = "机器人厄比：深灰色金属人形机器人，暗红发光的眼睛"
CAL_Y = "苏珊·凯文：清瘦的女性（不是男性），黑发向后束紧，神情冷淡"
CAL_70 = "苏珊·凯文：清瘦的老年女性（不是男性），灰白头发向后束，深色高领衣服"
CAL_75 = "苏珊·凯文：白发、清瘦的老年女性（不是男性），坐得笔直"
BYERLEY = "拜尔莱：六十岁左右、头发花白梳得整齐的男人，深色西装"
BALEY = "以利亚·贝莱：黑发、长脸、四十多岁的男人，穿灰褐色外套"
DANEEL = "机·丹尼尔：铜色短发、宽脸高颧骨、英俊的男人，浅青色衬衫"
SUITS = "穿白橙色太空衣、戴着头盔（面罩透明）的工程师"

# minor characters, not in the cast: one fixed description each, so they stay the same across panels
DAD = "George Weston, a slim man in his late thirties with short dark hair, wearing a plain dark suit"
MOM = "Grace Weston, an elegant, stern woman in her thirties with dark hair pinned up, wearing a plain pale blue dress"
MANAGER = "a fussy factory manager in a grey suit wearing pince-nez spectacles"
LANNING = "a very old man with white hair and a pale, tired face"
BOGERT = "a plump middle-aged mathematician with soft fleshy hands"
ASHE = "a cheerful young man in his twenties with a boyish face, in shirt sleeves and a tie"
ENDERBY = "a heavy-set middle-aged police commissioner with an ordinary round face, soft plump lips and thick old-fashioned glasses"
HELMET = {"powell": "a field engineer in his late twenties with brown hair and a thin brown moustache visible through the clear visor, wearing a bulky plain white and orange insulated planetary suit with the helmet on, plain fabric with no patches, no badges, no flags",
          "donovan": "a field engineer in his late twenties with tousled red hair and freckles visible through the clear visor, wearing a bulky plain white and orange insulated planetary suit with the helmet on, plain fabric with no patches, no badges, no flags"}
DANEEL_DESC = pilot["1-53"]["desc"]["daneel:caves"]


def P(pid, refs, scene, must, count=None, should=None, extra_not=None, narration=None, desc=None, no_text=None):
    ck = {"narration": narration if narration is not None else NAR[pid]}
    if count:
        ck["count"] = dict(zip(("humans", "robots"), count))
    ck["must"] = must
    if should:
        ck["should"] = should
    mn = list(COMMON)
    if no_text:                       # panel-specific wording of the no-text rule (e.g. a symbol is part of the picture)
        mn[2] = no_text
    ck["must_not"] = mn + (extra_not or [])
    p = {"id": pid, "refs": refs, "scene": scene, "checks": ck}
    if desc:
        p["desc"] = desc
    return p


panels = [
 P("1-01", [], "A lone humanoid robot standing in darkness, seen from the front, backlit by a cold blue glow, its head a smooth blank metal faceplate. Behind it, three parallel horizontal bars of white light glow in the dark, stacked one above another. Minimalist, mysterious, iconic.",
   ["一台人形机器人站在暗处（正面或剪影）", "画面里有三条上下平行排列的横向光带"], (0, 1), should=["机器人的脸是空白的金属面板，没有五官"],
   narration=NAR["1-01"] + NAR["1-02"] + NAR["1-03"] + "（1-01～03 共用此图，1-03 剪辑时推近）"),
 P("1-04", [], "A very long glowing horizontal timeline bar stretching across a starry deep-space background, with evenly spaced plain tick marks receding toward the right; at the far left end of the bar a single small bright marker.",
   ["一条横贯画面的刻度轴（等距的刻度线）", "轴的最左端有一个发光的游标/标记", "背景是星空或深空"], (0, 0), extra_not=["刻度上有数字"]),
 P("1-05", [], "Surreal scene in a dim empty room: a tall standing mirror. In front of the mirror stands a man in a plain grey suit, seen from behind. Inside the mirror, in his place, stands a humanoid steel robot in the same pose, facing out.",
   ["画面里有一面镜子", "镜子前站着一个人（背影）", "镜子里映出的是一台机器人，而不是那个人"], (1, 1)),
 P("1-06", ["calvin:old"], "A quiet study lined with bookshelves, soft daylight. The elderly Susan Calvin sits very straight in an armchair on the right, facing a young male reporter in his twenties in a plain jacket who sits across from her on the left, listening intently. Exactly two people.",
   [CAL_75, "她对面坐着一个年轻男子", "两人面对面坐着交谈"], (2, 0)),
 P("1-07", ["robbie", "gloria"], "Sunny suburban lawn in front of a 1950s retro-futurist house. The little girl Gloria runs laughing across the grass, and the huge chrome robot Robbie strides along beside her, playing. Exactly one girl and one robot.",
   [ROBBIE, GLORIA, "户外草地，阳光明媚", "两人在一起玩耍，气氛欢乐"], (1, 1)),
 P("1-08", ["robbie", "gloria"], "A big old tree on a sunny lawn. The little girl Gloria sprints toward the tree with her arm stretched out, her palm about to slap the trunk; a few steps behind her, farther from the tree, the huge chrome robot Robbie has deliberately slowed to a walk, letting her win. Exactly one girl and one robot.",
   [ROBBIE, GLORIA, "画面里有一棵大树", "葛洛莉雅冲向大树、手伸向树干，跑在前面", "小机在她身后，离树比她远"], (1, 1)),
 P("1-09", [], "Living room of a 1950s retro-futurist suburban home. %s and %s stand facing each other, arguing: she points firmly, he spreads his hands helplessly. Through a big window behind them, an empty back yard with an empty swing. Exactly two people." % (MOM, DAD),
   ["室内，一男一女两个大人在争执", "女人态度强硬（指着他或抱着胳膊），男人一脸无奈", "窗外是空荡荡的院子"], (2, 0)),
 P("1-10", ["gloria"], "%s and %s walk with their daughter, the little girl Gloria, behind %s, through a wide doorway into a vast, bright robot assembly hall full of clanking machinery and working robots." % (DAD, MOM, MANAGER),
   ["一男一女带着一个穿红裙的小女孩", "前面有一个人领路", "他们正走进一个宽敞明亮、有很多机器人在干活的工厂车间"],
   desc={"gloria": "a bored eight-year-old girl with dark pigtails, wearing a simple red dress and white socks"}),
 P("1-11", ["gloria"], "Inside a vast bright robot factory hall. In the foreground the little girl Gloria squeezes through a low steel guard railing and runs, arms waving and hair flying, toward the far end of the hall, where six or seven robots work around a round table. From the side, a big heavy yellow crawler tractor rolls along a marked lane.",
   [GLORIA, "女孩正穿过护栏，朝远处奔跑", "远处一张圆桌旁有几台机器人在干活", "室内工厂车间"], should=["侧面有一辆牵引机开过来"],
   desc={"gloria": "an excited eight-year-old girl with dark pigtails, wearing a simple red dress and white socks"}),
 pilot["1-12a"], pilot["1-12b"],
 P("1-12c", [], "Inside a bright robot factory hall. %s, pale and shaken, wipes his sweaty forehead with a handkerchief, with a faint trembling smile; beside him %s, her hair dishevelled, looks at him with stern suspicion. Exactly two people in the foreground." % (DAD, MOM),
   ["一个男人用手帕擦额头，神情狼狈", "旁边一个女人用怀疑、严厉的目光看着他", "背景是工厂车间"], (2, None),
   narration=cut("1-12", "爸爸这才承认")),
 P("1-13", ["robbie", "gloria"], "Inside a bright factory hall. The little girl Gloria clings tightly around the neck of the huge chrome robot Robbie, who holds her gently with both chrome arms, his eyes glowing deep red. A few steps away %s stands watching them, her stern face softening." % MOM,
   [ROBBIE, GLORIA, "女孩紧紧搂着小机的脖子", "旁边站着一个成年女人在看他们"], (2, 1),
   desc={"gloria": "an eight-year-old girl with dark pigtails, overjoyed and tearful, wearing a simple red dress and white socks"}),
 P("1-14", ["powell", "donovan"], "The blinding sunlit side of the planet Mercury: black sky, an enormous blazing white sun, glittering crystalline ground. An abandoned mining station of weathered domed buildings and a big bank of photocell panels. In front of it stand the two engineers Powell and Donovan in bulky suits, helmets on. Exactly two people.",
   ["水星：黑色天空、巨大刺眼的太阳、白亮的地面", "一座废弃的采矿站（建筑、光电板）", "两名" + SUITS], (2, 0), should=["一人棕发小胡子，一人红发雀斑"], desc=HELMET),
 P("1-15", ["speedy"], "High-angle view of the glaring white sunlit plain of Mercury under a black sky. In the middle a small pool of glowing molten selenium gives off wisps of gas. At a distance around it the sleek robot Speedy runs, staggering like a drunk, leaving a perfect ring of footprints in the crystalline ground around the pool.",
   ["水星地表：白亮的地面、黑色天空", "中间一个冒着气体的小池", SPEEDY, "地面上围着池子有一圈脚印或轨迹"], (0, 1)),
 P("1-16", [], "Schematic comic graphic on a dark blue background: a small round pool at the centre, a dashed circle around it, and a small robot figure standing on the circle. At the robot, two arrows of equal size point in opposite directions: an orange arrow pointing inward toward the pool, a teal arrow pointing outward away from it.",
   ["中央一个圆形的池子", "围着池子有一个圆圈（虚线或实线）", "圆圈上有一个小机器人", "两支方向相反的箭头：一支指向池子，一支背离池子"], (0, None)),
 P("1-17", ["powell"], "The blinding sunlit plain of Mercury under a black sky and a huge white sun. The engineer Powell, suited with his helmet on, jumps down from the shoulders of a giant, clumsy, primitive riding robot, landing on the glittering ground beside its huge legs. Exactly one human and one robot.",
   ["水星强光：黑色天空、白亮地面", "一台巨大笨重的老式机器人", "鲍尔正从它肩上跳下来（人在半空或刚落到它脚边）", "鲍尔：穿白橙色太空衣、戴着头盔"], (1, 1), desc=HELMET),
 pilot["1-18"],
 P("1-19", ["robbie", "gloria", "speedy"], "Split comic composition divided down the middle by a thin vertical silver mirror strip. Left half: on a sunny lawn a little girl in a red dress hugs the huge chrome robot Robbie. Right half: on the blinding white surface of Mercury under a black sky, the sleek grey and orange robot Speedy carries an engineer in a white and orange spacesuit in his arms.",
   ["画面左右分成两半", "左半边：穿红裙的小女孩和镀铬大机器人", "右半边：水星上，灰橙色机器人抱着一个穿太空衣的人"], should=["中间有一条竖立的镜面分隔"],
   desc={"gloria": "a little girl with dark pigtails in a red dress"}),
 P("1-20", ["calvin:young"], "A sleek 1950s retro-futurist corporate headquarters of a robot company, glass and steel, plain facade without signs. In the foreground the young robopsychologist Susan Calvin walks toward it, briefcase in hand, cool and self-possessed.",
   [CAL_Y, "背景是一座现代风格的公司大楼"], (1, 0), extra_not=["大楼上有招牌或公司名"]),
 P("1-21", ["calvin:young"], "A quiet robotics laboratory. Susan Calvin sits alone at a workbench, composed and cold, beside a humanoid robot that stands patiently next to her; she looks more at ease with it than with people. Exactly one human and one robot.",
   [CAL_Y, "她身旁有一台机器人", "她独自一人，没有和别人在一起"], (1, 1)),
 P("1-22", [], "Side-view cutaway of a humanoid robot's metal head against a dark background: the cut-away skull reveals a luminous web of glowing branching lines inside, like thoughts.",
   ["机器人头部的剖面/侧切图", "头里面有发光的、分叉的线条网络"], (0, 1)),
 P("1-23", ["herbie"], "A long corridor in a robot company's laboratory building. The young technician Milton Ashe, %s, has stopped mid-step and stares, startled, at the humanoid robot Herbie walking beside him. Exactly one human and one robot." % ASHE,
   ["走廊里", "一个年轻男子停下脚步，神情吃惊", HERBIE + "，在他身边"], (1, 1)),
 P("1-24", ["calvin:young"], "Close view of the corner of a conference table. Susan Calvin sits with her arms folded, cold and sharp. Around the table only the hands and sleeves of three men are visible at the edges of the frame: one plump hand filing the nails of the other, and a cigar trailing smoke from an ashtray.",
   [CAL_Y, "一张会议桌", "雪茄和烟雾"], should=["其他人只露出手或袖子，看不到完整的脸"]),
 P("1-25", ["herbie"], "Close-up of the steel-grey metal face of the robot Herbie with two deep dark red glowing photoelectric eyes. From the edge of the frame a plump man's hand reaches in and rests on the table in front of him.",
   ["厄比面部特写：深灰色金属脸，暗红发光的眼睛", "画框边缘伸进来一只人手"], (None, 1)),
 P("1-26", ["calvin:young"], "Close-up of Susan Calvin's face in three-quarter view: her thin lips now wear a touch of soft red lipstick, and there is a faint, hopeful softness in her cold grey eyes.",
   ["女性面部特写", "嘴唇上涂了口红", "神情比平时柔和"], (1, 0),
   desc={"calvin:young": "a thin woman of about thirty-eight, plain pale face, dark hair pinned back tightly, cold grey eyes, wearing a dark high-necked blouse"}),
 P("1-27a", [], "Tense office scene: a chair tipped over and rocking on the floor, a dropped cigar smoking on the carpet. Behind it %s, standing, red-faced with fury, points accusingly at %s, who stands defiant." % (LANNING, BOGERT),
   ["一把翻倒或摇晃的椅子", "地上一支掉落的雪茄", "两个男人对峙：一个白发老人愤怒地指着另一个"], (2, 0),
   narration=cut("1-27", "", "艾席拉着")),
 P("1-27b", ["calvin:young"], "%s leans close to Susan Calvin, smiling and whispering to her, holding up a pencil sketch of a small suburban house drawn on paper. Calvin stands frozen, her face stiff with shock. Exactly two people." % ASHE,
   [CAL_Y, "一个年轻男子拿着一张房子草图给她看，凑近她说话", "凯文僵住，神情震惊"], (2, 0),
   narration=cut("1-27", "艾席拉着")),
 P("1-28", [], "Extreme close-up of a robot's glowing dark red photoelectric eye in a steel-grey metal face; in the glassy surface of the eye, tiny reflections of several disappointed human faces.",
   ["机器人眼睛特写，暗红色的光"], should=["眼睛的表面映出几张失落的人脸"]),
 P("1-29", ["herbie"], "%s and %s sit side by side at a table strewn with blank papers and pencils, frustrated and stubborn, working at a problem; the robot Herbie stands silent beside the table. Exactly two humans and one robot." % (LANNING, BOGERT),
   ["两个男人坐在桌前，面前摊着纸和笔", "一个白发老人，一个中年胖男人", HERBIE + "，站在一旁"], (2, 1)),
 P("1-30", ["calvin:young", "herbie"], "Dramatic scene: Susan Calvin leans forward and advances relentlessly on the robot Herbie, who has sunk to his knees in front of her, his steel hands raised to his head in anguish. Exactly one woman and one robot.",
   [CAL_Y, HERBIE, "厄比跪倒在地，双手抱头或捂着头", "凯文向他逼近，居高临下"], (1, 1)),
 pilot["1-31"],
 P("1-32", [], "Dark silhouette of a collapsed humanoid robot lying motionless on a floor, lit faintly by cold light from a window, almost lost in deep shadow, fading to black.",
   ["一台倒在地上的人形机器人剪影", "画面很暗，大部分是阴影"], (0, 1)),
 P("1-33", [], "Earth seen from space, its surface divided into four glowing regions by bright lines of light. Around the globe stand four colossal glowing computer towers made of circuitry, one beside each region.",
   ["太空中的地球", "地球表面被分成四块区域", "四座巨大的计算机/电路塔"], (0, None)),
 P("1-34", ["byerley"], "A spacious, sober government office with tall windows overlooking a futuristic city. Stephen Byerley sits behind a large desk, calm and unreadable. Exactly one person.",
   [BYERLEY, "宽敞的办公室，大办公桌"], (1, 0)),
 P("1-35", [], "A vast steel warehouse yard piled with mountains of steel beams and plates, stacked impossibly high under a hazy sky, a tiny worker dwarfed at the base.",
   ["堆积如山的钢材（钢梁、钢板）", "钢材堆远远高于人"]),
 P("1-36a", [], "A huge unfinished canal construction site in a dry Mexican landscape: a collapsed section of the canal wall has slid into the channel, idle excavators stand still, the work has stopped.",
   ["一条修到一半的运河工地", "有塌方：渠壁塌下来", "工程停着，没有在干活"], narration=cut("1-36", "", "天津")),
 P("1-36b", [], "A long hall of hydroponic farming tanks, the tanks drained and dark, the grow lights switched off; at the far end a crowd of workers in plain overalls stand idle, out of work.",
   ["一排排水耕槽（种植槽）", "槽是空的或关闭的，灯熄了", "远处一群无事可做的工人"], narration=cut("1-36", "天津")),
 P("1-37", [], "Top-down view of several personnel dossiers spread on a desk, their pages covered only in illegible grey scribble lines and blurred photo-less boxes; on each dossier the same small round symbol of a human silhouette is circled in red pencil.",
   ["桌上摊着几份档案", "每份档案上都有同一个圆形图案，被红笔圈出来"], (0, 0),
   no_text="画面里有可读的文字、字母或数字（档案上被圈出的那个图案不算）"),
 P("1-38", ["byerley"], "Night. Stephen Byerley sits at a desk under the pool of light from a single desk lamp, frowning, deep in thought, the room around him dark. Exactly one person.",
   [BYERLEY, "夜里，台灯下", "皱眉沉思"], (1, 0)),
 P("1-39", ["byerley", "calvin:main"], "A wood-panelled study with a lit fireplace. Stephen Byerley and the elderly Susan Calvin sit in armchairs facing each other by the fire, in serious conversation. Exactly two people.",
   [BYERLEY, CAL_70, "书房里有壁炉，炉火在烧", "两人面对面坐着谈话"], (2, 0)),
 P("1-40", ["calvin:main"], "Close-up profile of the elderly Susan Calvin, her severe face lit warm orange by firelight from one side, the rest in shadow, certain and calm.",
   [CAL_70, "侧脸特写", "一侧被炉火映成暖橙色"], (1, 0)),
 P("1-41", [], "The Earth floating in space, gently cradled from below by a vast luminous web of glowing threads, like caring hands.",
   ["太空中的地球", "一张发光的网从下面托着地球"], (0, 0)),
 P("1-42", [], "An empty leather executive chair behind a big drafting desk with rolled-up plans, in a quiet office; through the large window behind it, far away, a lone man in plain work clothes walks toward a brand-new factory building.",
   ["一把空着的办公椅（主管的座位）"], should=["窗外远处一个人走向一座新厂房"]),
 P("1-43", ["byerley"], "Stephen Byerley stands in a dim room lit by the glow of a huge computer console, holding a single sheet of paper, his face grave and troubled. Exactly one person.",
   [BYERLEY, "手里拿着一张纸", "神情凝重", "背景有大型计算机的光"], (1, 0)),
 P("1-44a", [], "Dramatic montage collage: a raging storm, a battlefield with smoke and tanks, and a jagged rising and falling line graph, all swirling together and merging into one bright central glow of light.",
   ["风暴", "战场（硝烟、战车或士兵）", "这些画面汇入中间一团亮光"], should=["一条起伏的曲线"], extra_not=["坐标轴上有数字"],
   narration=cut("1-44", "", "她甚至设想")),
 P("1-44b", [], "A quiet, simple agrarian landscape: a few small farmhouses scattered among green fields and orchards under a calm sky, a farmer with a horse-drawn plough far away.",
   ["宁静的田野和农舍", "看起来简单、人很少的农业乡村"], narration=cut("1-44", "她甚至设想")),
 P("1-45", [], "A giant brass balance scale floating in a dark void. On the left pan stands one single small human figure; on the right pan stands a dense crowd of many tiny people. The beam is level.",
   ["一架天平", "一边托盘上只有一个人", "另一边托盘上是一大群人"]),
 P("1-46", [], "Close-up of the centre of a giant brass balance scale in dramatic darkness, its beam perfectly level and still, a single beam of light falling on it.",
   ["天平的特写（横梁、支点）", "横梁是平的"], (0, 0)),
 pilot["1-47"],
 P("1-48", [], "On a terrace of an airy, sparsely populated world, a tall, healthy Spacer man in a long pristine white robe stands calmly, attended by a humanoid metal robot servant. Behind them, the night sky is filled with many small planets scattered among the stars. Exactly one human and one robot.",
   ["一个穿白色长袍的人", "他身边有一台机器人", "天空中散布着多颗星球"], (1, 1)),
 P("1-49", [], "A crowded open-plan police office inside an enclosed city, lit by flat artificial light. In the middle, an empty desk with its chair pushed back; beside it stands a robot clerk with a smooth, hard, pale white plastic shell and a fixed, foolish grin, holding a stack of folders.",
   ["室内的警局办公区", "一个空着的工位", "工位旁站着一台白色塑料外壳、脸上挂着呆笑的机器人"]),
 P("1-50", ["baley"], "The commissioner's office. Elijah Baley stands at a tall window, looking out at rain streaming down the glass; behind him, seated at his desk, %s. Exactly two people." % ENDERBY,
   [BALEY, "窗外在下雨（玻璃上有雨水）", "贝莱站在窗前望着雨"], (2, 0), should=["屋里还有一个戴眼镜的胖男人坐在桌后"]),
 P("1-51", ["baley"], "%s leans forward across his desk, talking earnestly; across the desk, Elijah Baley listens, his face darkening, jaw clenched. Exactly two people." % ENDERBY,
   [BALEY, "桌子对面是一个戴厚眼镜的胖男人，在说话", "贝莱脸色阴沉"], (2, 0)),
 P("1-52", ["daneel:caves"], "A row of identical closed sliding doors set in a grey steel wall. Beside one of the doors stands a tall man with a broad face, high cheekbones and short copper-coloured hair, calm and perfectly still. Exactly one person.",
   ["一排关着的门", DANEEL + "，站在门边"], (1, 0), desc={"daneel:caves": DANEEL_DESC}),
 pilot["1-53"],
 P("1-54a", ["baley"], "Close-up of Elijah Baley, uneasy and sweating, running his damp hand back through his dark hair, eyes lowered. Exactly one person.",
   [BALEY, "他用手往头发里拨", "神情不自在"], (1, 0), narration=cut("1-54", "", "才重新")),
 P("1-54b", ["baley", "daneel:caves"], "Close-up of a handshake: two right hands clasped firmly. One sleeve is a rumpled grey-brown coat sleeve, the other a plain pale teal shirt sleeve. Only the hands and forearms are in frame.",
   ["两只手握在一起（握手特写）", "一只是灰褐色袖子，另一只是浅青色袖子"], narration=cut("1-54", "才重新")),
 P("1-55", ["daneel:caves"], "Portrait of R. Daneel Olivaw facing the viewer, calm and perfectly composed, in a grey corridor. Head and shoulders.",
   [DANEEL, "正脸，平静"], (1, 0), desc={"daneel:caves": DANEEL_DESC}),
 P("1-56", [], "Cosmic split composition. On the left, many small green and blue planets scattered thinly in space. On the right, the huge Earth, its surface crammed with dense steel city domes and countless tiny lights.",
   ["左边：许多小星球散布在太空", "右边：一颗很大的地球，上面密密麻麻全是城市和灯光"], (0, 0), narration=NAR["1-56"].split("｜")[0]),
 P("1-56b", [], "A single elegant isolated mansion on a vast empty estate under a pale sky, rolling fields to the horizon, rows of robots working the fields far away, an atmosphere of utter solitude.",
   ["一座孤零零的宅邸，周围是广阔的空地", "远处田里有机器人在干活"], (0, None), narration="（下一集预告）" + NAR["1-56"].split("｜")[1]),
 P("1-57", ["daneel:caves"], "R. Daneel Olivaw standing perfectly still in a grey enclosed corridor, full figure, looking calmly straight at the viewer, cold artificial light.",
   [DANEEL, "全身站立，一动不动", "看着镜头"], (1, 0), desc={"daneel:caves": DANEEL_DESC}),
]

# counts given as (humans, None) etc.: keep only the numbers
for p in panels:
    c = p["checks"].get("count")
    if c:
        p["checks"]["count"] = {k: v for k, v in c.items() if v is not None}
ids = [p["id"] for p in panels]
assert len(ids) == len(set(ids))
spec["panels"] = panels
json.dump(spec, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(panels), "panels")
for p in panels:
    print(p["id"], "|", p["checks"]["narration"][:40])
