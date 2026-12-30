#!/usr/bin/env python3
"""Redraw of the 45 panels found by the DeepSeek film review (scripts/reviews/foundation-video-review-2026-12-29.md).
Draws candidates only -- studio/panel-candidates/foundation/review/<id>.tN.png; the panels in use are not touched.
  python3 panels/foundation/redo_review.py <id,id|t2i|edit|all> -n 2 [--seed 10]       (Pillow python: borders are cropped)
images: old = the panel being replaced; p:4-24 = another panel; b:x = studio/baseline/review/x.png; n:4-26 = chosen redraw; else assets/cast"""
import argparse, json, os, sys, time, zlib
from PIL import Image, ImageChops
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); sys.path.insert(0, R + "/tools")
from gen_panels import EDIT_TAIL, EDIT_NEG, TAIL, FIGURE_CLAUSES, ref_file
from gen_cast import zimage, render, comfy, build_keyframe
STYLE = json.load(open(R + "/assets/foundation-cast.json"))["style"]
SCENIC = STYLE
for c in FIGURE_CLAUSES: SCENIC = SCENIC.replace(c, "")
B, C, CUT = R + "/studio/baseline/review/", R + "/studio/panel-candidates/foundation/review/", R + "/studio/baseline/review/cut/"
K = "Keep image 1 exactly the same: same camera, same people, same poses, same background. "
TWO, ONE = " Exactly two people.", " Exactly one person."
FAR = "far-future architecture of smooth pale metal with rounded corners, long window bands and curved terraces"
T2I = {
 "b:street": (0, "A street on a lower level of a planet-wide far-future city, entirely indoors under a high dark metal ceiling with rows of light panels. Walls of worn rust-coloured metal with rounded corners, round doorways, oval windows, thick conduits, a raised walkway, patches of steam, dirty metal floor. Poor and grimy but clearly the far future. No sky, no people."),
 "b:campus": (0, "The courtyard of a far-future university under an immense transparent dome with a soft artificial daylight glow; low curved buildings of smooth cream metal with rounded corners and long teal window bands, stacked terraces with hanging plants, a few round trees in circular planters, a smooth pale floor. No people."),
 "b:siwenna": (0, "A windswept frontier planet with ochre rocks: a small streamlined far-future shuttle craft with a smooth hull and no wheels stands landed on three legs on the left; on the right a large old far-future residence of weathered pale metal, rounded terraces, a shallow dome and tall narrow windows. No people."),
 "b:enderby": (1, "Character sheet: full-body view of one heavy-set middle-aged man, a city police commissioner, round soft face with plump lips, thinning dark brown hair combed over, clean-shaven, thick round old-fashioned glasses, wearing a plain dark teal high-collared uniform tunic with a belt and dark trousers. Standing, arms at his sides, worried expression. Plain light grey background."),
 "1-56b": (0, "One single low far-future residence, a wide shallow white dome with a long dark window band, standing alone in the middle of an immense empty estate; endless flat fields and orchards to the horizon, a few tiny slim copper-coloured robots working in the fields far away. Pale teal sky. Utter solitude. Empty bare earth in the foreground."),
 "2-07": (0, "Symmetrical frontal view down a narrow blind passage. Three huge smooth grey metal walls: one on the left, one on the right, and one tall blank wall closing the far end, without any door or opening. The whole passage is jammed full, from the left wall to the right wall and from front to back, with a dense crowd of identical slim dark-blue robots, standing motionless shoulder to shoulder, heads in even rows, facing the viewer. No free floor anywhere. Cold light from above."),
 "3-08": (0, "Night. A sleek wingless far-future flying craft shaped like a smooth teardrop, with a glowing blue engine, races upward and away at the top left of the frame. Below it on a dark empty plain a huge five-pointed star-shaped temple building of smooth stone and metal, seen from above at an angle, is bursting apart in an enormous orange fireball, debris flying."),
 "3-57": (0, "Night. A huge far-future university complex on fire: smooth rounded pale metal towers with long window bands, linked by curved sky bridges, a broken shallow dome, flames and thick black smoke pouring from the windows. In the dark sky above, three small sleek dark spacecraft fly away. No columns, no brick."),
 "4-12": (1, "Night. The entrance of a far-future city hall: a smooth pale metal facade with rounded corners, long glowing window bands and a wide round-cornered glass doorway, light strips set in the ground. Six alert young men in plain simple civilian jackets stand guard in front of the door with small hand weapons lowered. Seen from the front at some distance."),
 "4-29": (0, "Extreme close-up of the grip of a far-future sidearm hanging in a dark leather holster on a steel wall; the smooth dark grip fills the frame. Set in the grip is one large round golden emblem in relief: a radiant sun with many rays, and across the middle of the sun, overlapping it, the slim silhouette of a cigar-shaped starship. Only one emblem. Behind, out of focus, molten steel glows orange in a mill. No hands, no people, no stars."),
 "4-37": (1, "A small far-future kitchen of smooth cream and teal panels with rounded corners. All appliances are dead and dark: a round wall oven with a dark glass door, a dark egg-shaped washing machine, unlit light strips. A woman in a simple rust-red high-collared household dress stands at the counter holding up a small knife with a smooth metal handle, frowning at it in frustration, an uncut loaf of bread before her. Only daylight from an oval window." + ONE),
}
EDIT = {
 "1-54ax": (["old", "baley"], K + "Change only his clothes: instead of the suit, shirt and necktie he wears exactly the closed jacket of the man in image 2, buttoned up to the neck." + ONE),
 "3-28x": (["b:street_near", "dors"], "In the street of image 1, seen from the knees up: on the right the woman from image 2, exactly her face, hair and costume, stands in a fighting stance with a long knife in each hand, blades pointing forward. On the left a big burly man with a black moustache in a worn grey sleeveless work shirt stumbles back from her, one hand pressed to his cheek, frightened. Far behind a few men in worn overalls run away." ),
 # second steps, one change each; "1-53x" is a candidate for 1-53
 "1-53x": (["old"], K + "Change only the shirt of the man on the right: remove the chest pocket and the dark shoulder straps, the shirt is plain pale mint green there. His arms still hang down at his sides." + TWO),
 "2-06bx": (["c:2-06b.t1"], K + "Remove the small second man far behind in the doorway: behind the red-haired man there is only a bright empty room. The man in front raises both empty hands in alarm. The doorway is a plain round-cornered metal sliding door."),
 "2-06cx": (["old", "b:enderby"], K + "Change only the man sitting behind the desk at the left: he has the round face, the brown hair, the round glasses and the dark teal shirt of the man in image 2. He still sits at the desk, holding his head in both hands. The two men walking in front stay exactly as they are. Exactly three people."),
 "3-21x": (["b:campus_near", "dors", "seldon:young"], "In front of the building of image 1, seen from the waist up, both large in the frame: on the left the woman from image 2 smiles and holds out her hand in greeting; on the right the man from image 3 takes her hand. Both keep exactly the face, hair and costume of their image." + TWO),
 "2-40": (["solaria"], "The same white dome house, fields and orchards as image 1, now seen from close by, at eye level: the white dome house stands large in the middle, its round door open and dark inside. The place is abandoned: weeds and tall grass grow over the wide path and against the walls, the orchard is wild. A grey overcast sky. Three slim robots like those in image 1 stand about idle. No people."),
 "4-34a": (["b:hand"], "Keep the dark hall and the audience of image 1. The giant glowing cyan hologram hand is turned around: we see the back of the hand. Smooth skin with four knuckles, thin tendons and a clear oval fingernail at the tip of every finger. All the creases of the palm are gone."),
 "b:oldrobot": (["p:1-18"], "Show only the big dull mauve-grey robot that stands at the far left of image 1, with the same boxy head, the same antenna, the same round shoulders and the same thick jointed limbs. Full body, front view, standing alone, very bulky and clumsy, plain light grey background. No astronaut, no other robot."),
 "b:enderby_bare": (["b:enderby"], "The same man as image 1, same face, hair and costume. Remove only his glasses: he has a bare face and squints short-sightedly." + ONE),
 "1-08": (["old", "p:1-07"], K + "Change only the clothes of the girl: she wears exactly the clothes of the girl in image 2, the red pinafore dress over the white short-sleeved blouse."),
 "1-12b": (["p:1-11"], "The same yellow tractor of image 1 with the same big black rubber tyres on wheels, now seen from very close and very low, from the floor, rolling straight toward the viewer: the huge front tyres and the grille fill the frame, dust and grit fly up, strong sense of speed. The same factory hall behind it. The driver's seat is empty. No people, no robots, no caterpillar tracks."),
 "1-17": (["old", "b:oldrobot"], "Keep the astronaut, the ground, the black sky and the sun of image 1 exactly the same. Replace the rust-red robot behind him with the robot from image 2, exactly its shape and its mauve-grey colour, at the same place and the same giant size."),
 "1-53": (["old", "p:1-54b"], K + "Change only the shirt of the man on the right: it is exactly the shirt of the man on the right in image 2, with no chest pocket and nothing on the shoulders. The hands do not touch." + TWO),
 "1-54a": (["old", "p:1-54b"], K + "Change only his clothes: he wears exactly the coat and the shirt of the man on the left in image 2, no necktie, no white shirt." + ONE),
 "2-06b": (["b:enderby_bare", "daneel:caves"], "Dawn, at the entrance of a smooth white dome house. On the right, seen from the waist up, large, the man from image 1 stands alarmed and squinting, both empty hands raised in front of him, while a pair of round glasses falls through the air below his hands. On the left, in the open sliding doorway of the dome, a few steps away, stands the man from image 2, calm. Both keep exactly the face, hair and costume of their image." + TWO),
 "2-06c": (["old", "b:enderby", "p:2-06"], "Keep the room and the composition of image 1. Redraw the man sitting at the desk as the man from image 2, his face buried in his hands. Redraw the two men in front as the two men of image 3, exactly their faces and clothes, walking out of the door side by side. Exactly three people."),
 "3-15": (["old", "p:3-14"], K + "Change only the robe of the man on the throne: it is exactly the robe of the man on the throne in image 2. He smiles scornfully with one corner of his mouth."),
 "3-21": (["b:campus", "dors", "seldon:young"], "In the courtyard of image 1; the transparent dome now arches over the whole courtyard, its ribs crossing the sky above, no clouds. Seen from the waist up: on the left the woman from image 2 smiles and holds out her hand in greeting to the man from image 3 on the right, who takes it. Both keep exactly the face, hair and costume of their image." + TWO),
 "3-26b": (["b:street", "raych"], "In the street of image 1. In the right foreground, seen from the knees up, the boy from image 2 leans against the metal wall with his hands in his pockets, grinning cheekily at the viewer. A few poor passers-by in simple worn overalls far behind."),
 "3-28": (["b:street", "dors", "old"], "In the street of image 1. In the middle the woman from image 2 stands in a fighting stance, a long knife held in each hand. On the left the big man with the black moustache from image 3 staggers back, holding his cheek with one hand, wearing a worn grey sleeveless work shirt; his knife lies on the floor. In the background a few roughs in worn overalls back away, shocked."),
 "3-32b": (["old", "rashelle", "p:3-32a"], K + "Redraw the woman on the left as the woman from image 2 with exactly her face, hair and robe; she holds the small hand weapon. The hall is the hall of image 3. Exactly three people."),
 "3-35": (["old", "daneel:hummin:head"], K + "Change only the hair of the man on the right: plain smooth short dark hair exactly like the man in image 2, with no mark and no letter in it. The left half of his face lies in deep shadow." + TWO),
 "3-40": (["b:street"], "In the street of image 1, now crowded: many people of the far future in simple tunics, overalls and robes, seen from behind, look up. Above them floats a large glowing pale-cyan hologram of the head and shoulders of a small boy, speaking. White leaflets flutter through the air and lie on the floor. No backpacks."),
 "3-45": (["old", "p:3-46"], "Keep the composition of image 1. The young man in front wears exactly the green short-sleeved shirt and the belt of the man in image 2; he stands stiffly, his eyes are open, with normal dark pupils, staring blankly into the distance. The rows of people behind him wear plain green gardeners' smocks or long court robes. Replace the palace in the background with an immense far-future imperial palace of white and gold metal, with slender towers and shallow domes."),
 "3-53": (["old", "dors"], K + "Remove the knife completely. Her raised hand is empty, flat and stiff like the edge of a blade, ready to strike with the side of the hand." + ONE),
 "3-56": (["p:3-55"], "The same woman on the same pillow as image 1, same hair, same clothes, seen a little closer. Her expression has changed: the face is completely still and slack, mouth slightly open, the eyes are open with normal pupils but dull, without any highlight, staring past the viewer at nothing. The light is colder and dimmer." + ONE),
 "4-17": (["old"], K + "Change only the view through the window: the whole city outside is pitch dark, all buildings are black silhouettes without a single lit window; only one single temple with a pointed dome far away glows brightly."),
 "4-19": (["old", "wienis", "wienis:main:head"], K + "Redraw the man on the left as the man from image 2 and image 3, with exactly that face, normal human nose, hair and costume, his face twisted with rage, firing the hand weapon. The beam stops in mid-air at a faint glowing shell of light around the seated man, who stays exactly as he is." + TWO),
 "4-21": (["vault", "hardin:old"], "Keep image 1 exactly the same: same camera, same stone room, same glass room, empty, same dark grey chairs. Add only one person: the man from image 2, with exactly his face and costume with the blue sash, sits on one of the dark grey chairs at the right front, turned toward the viewer, leaning back, thoughtful." + ONE),
 "4-26": (["old", "p:4-24"], K + "Redraw the person in the red cloak as the grey-haired man in the red cloak from image 2, seen in profile, pleading with raised hands. The two officers wear exactly the plain grey uniforms of image 2."),
 "4-38": (["old", "sutt", "sutt:main:head"], K + "Redraw the man in front as the man from image 2 and image 3, with exactly that face, clean-shaven, that hair and that costume; he looks back angrily while the two guards hold his arms. The guards wear plain dark tunics, bare-headed. Exactly three people."),
 "4-39": (["old", "terminus"], "Keep the composition of image 1: the cheering crowd on the square and the three tall statues side by side, dark against the sky; the statues are three men in long coats, holding nothing. Replace all the houses around the square with the far-future city of image 2: smooth pale metal towers, teal glass domes, sky bridges. Plain coloured banners without writing."),
 "4-40": (["b:siwenna", "riose"], "In the place of image 1. In the foreground on the right of the middle, seen from the knees up, the man from image 2 walks toward the viewer, away from the landed craft, his short cape blowing in the wind, chin raised, exactly the face and costume of image 2." + ONE),
 "4-42": (["p:4-41", "barr", "riose"], "The same study as image 1, same bookshelves, same wall, same chair. The man from image 2 stands on the left and the man from image 3 stands on the right, face to face, seen from the knees up; the man on the right has taken a step back, his jaw set, defiant; the old man is calm and grave. Both keep exactly the face and costume of their image." + TWO),
 "4-44": (["old"], K + "Change only the ground at the lower left: instead of the old houses and the church tower there are a few low round far-future dwellings of patched pale metal, like shallow domes with round windows, and tiny people looking up. Remove the pointed tree."),
 "4-45": (["old", "brodrig", "barr"], K + "Redraw the bald man on the right as the man from image 2, with exactly his face, hair and pale grey uniform, watching coldly. Redraw the old man at the far left as the man from image 3, with exactly his face and dark blue coat. The bearded man in the middle and the young general stay exactly as they are. Exactly four people."),
 "4-47": (["old"], K + "Change only the money: instead of printed banknotes there are thin plain blank slips of shiny gold plastic without any print, one in his raised hand and several fluttering in the air." + TWO),
 "4-48": (["old", "cleon2:sick:head"], K + "Change only the crystal the old man holds up: a heavy clear crystal block, and inside it a small white bust of the man from image 2." + TWO),
 "4-53": (["old", "terminus"], "Keep the five starships and the cheering crowd of image 1 exactly the same. Replace all the buildings behind the crowd with the far-future city of image 2: slender white towers, teal glass domes, sky bridges, smooth rounded walls. Teal evening sky."),
 "4-58": (["old", "terminus"], "Keep the man with the cigar of image 1 exactly the same. Replace everything behind him: he stands on a smooth curved far-future balcony with a glowing light strip, and behind him at night lies the far-future city of image 2 with slender white towers, glowing window bands and teal domes. No lantern, no string lights, no wooden wall." + ONE),
 "4-62": (["p:4-61"], "Keep image 1 exactly the same: same room, same glass room, same audience in the same seats, same pale see-through blue-white hologram of the old man in the wheelchair. The camera is a little closer. Only two changes: the hologram raises one hand, explaining; and the people in the front seats turn their heads to each other, puzzled."),
 "5-34": (["old", "p:5-33b"], "Keep the man of image 1 exactly the same: same face, hair, coat, pose and size. Replace the plain grey background with the place of image 2: the low rounded pale metal buildings with ivy and the broken steel towers in the haze, under a darker stormy sky." + ONE),
 "5-38": (["old"], K + "Change only the faces and the hair of the six men so that they are six clearly different people: from left to right a grey-haired old man, a bald man, a blond young man, a dark-skinned man with a short beard, a red-haired man with a moustache, a heavy man with a double chin. All have the same dull, empty, tired look. The black uniforms stay the same. Exactly six people."),
 "5-54": (["old", "arkady"], K + "Change only the clothes of the girl below the waist: under the tunic she wears exactly the loose rust-red trousers and the boots of the girl in image 2. No bare legs." + TWO),
}
def trim(src, name):
    """panels drawn from text sometimes carry a pale frame: cut it off, keep 7:4"""
    os.makedirs(CUT, exist_ok=True); im = Image.open(src).convert("RGB"); w, h = im.size
    if w < h: return src
    pale = lambda box: min(im.crop(box).resize((1, 1), Image.BOX).getpixel((0, 0))) > 205
    if pale((0, 0, 8, h)) and pale((w - 8, 0, w, h)) and pale((0, 0, w, 6)) and pale((0, h - 6, w, h)):
        im = im.crop((58, 40, w - 58, h - 40)); im = im.resize((w, h), Image.LANCZOS)
    f = CUT + name + ".png"; im.save(f); return f
def image(pid, n):
    pid = pid.rstrip("xyz")
    if n == "old": return trim(R + "/studio/baseline/old-review/%s.png" % pid, pid + "-old")
    if n[:2] == "p:": return trim(R + "/panels/foundation/ep%s/%s.png" % (n[2], n[2:]), n[2:])
    if n[:2] == "b:": return B + n[2:] + ".png"
    if n[:2] == "c:": return C + n[2:] + ".png"      # a candidate of this redraw, as the base of a next step
    if n[:2] == "n:": return C + n[2:] + ".pick.png"
    return ref_file("ep1", pid, n)
def wf(pid, seed):
    portrait = pid in ("b:enderby", "b:enderby_bare", "b:oldrobot"); w, h = (768, 1344) if portrait else (1344, 768)
    if pid in T2I:
        fig, scene = T2I[pid]; return zimage("%s. %s %s" % (STYLE if fig else SCENIC, scene, TAIL), w, h, seed, "talkbook_panel")
    imgs, edit = EDIT[pid]; up = [comfy.upload(f, subfolder="talkbook/review-" + os.path.basename(os.path.dirname(f))) for f in (image(pid, n) for n in imgs)]
    g = build_keyframe(up[0], edit + EDIT_TAIL, w, h, seed, steps=20, cfg=2.5, ref2=up[1] if len(up) > 1 else None, lora=False, neg=EDIT_NEG, prefix="talkbook_panel")
    if len(up) > 2:
        g["44"] = {"class_type": "LoadImage", "inputs": {"image": up[2]}}
        for k in ("34", "35"): g[k]["inputs"]["image3"] = ["44", 0]
    return g
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ids"); ap.add_argument("-n", type=int, default=2); ap.add_argument("--seed", type=int, default=0); a = ap.parse_args()
    ids = {"t2i": list(T2I), "edit": list(EDIT), "all": list(T2I) + list(EDIT)}.get(a.ids) or a.ids.split(",")
    for pid in ids:
        for k in range(a.seed + 1, a.seed + a.n + 1):
            f = C + "%s.t%d.png" % (pid.replace(":", "_"), k)
            if os.path.exists(f): continue
            try: t = time.time(); render(wf(pid, (zlib.crc32(pid.encode()) + 1000 * k) & 0xFFFFFFFF), f); print(pid, k, "%.0fs" % (time.time() - t), flush=True)
            except Exception as e: print(pid, k, "ERROR", type(e).__name__, e, flush=True)
