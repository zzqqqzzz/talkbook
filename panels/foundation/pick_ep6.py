#!/usr/bin/env python3
"""EP6: the drawing chosen by eye for each panel whose automatic pick was not the right one. Copies it into place and records it
as "manual" in ep6-checks.json (Keys page: 人工通过). Run after the last gen_panels.py round."""
import json, os, shutil
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); D, C = "studio/panel-candidates/foundation/ep6/", "studio/baseline/comp/ep6/"
PICK = {
 "6-05": (D+"6-05.t32.png", "谢顿与布拉诺都对，座位与定型图一致"),
 "6-06": (D+"6-06.t1.png", "所谓砖房是端点星定型图里的矮房"),
 "6-08": (D+"6-08.t32.png", "窗外是端点星定型图的塔与浮空圆盘"),
 "6-09": (D+"6-09.t11.png", "夜色使灰外套偏绿"),
 "6-10": (D+"6-10.pil.png", "定型图出的画面，手下的光手工修正"),
 "6-12": (D+"6-12.t41.png", "象征画面：手从下面托住光线"),
 "6-23": (D+"6-23.t41.png", "舰队无机翼，成两列"),
 "6-25": (D+"6-25.t22.png", "星与星之间有光线相连"),
 "6-27a": (D+"6-27a.t21.png", "双手按在发光台面上"),
 "6-30": (C+"6-30-h2.png", "分步加人：三个人都与定型图一致"),
 "6-34": (D+"6-34.pil.png", "定型图出的侧面像，耳后的突起手工画上"),
 "6-36": (D+"6-36.t22.png", "灯全灭，机器人停在原地"),
 "6-37": (C+"6-37-w1.png", "菲龙拉着健比不动的手，手电光落在脚下"),
 "6-38": (D+"6-38.t51.png", "飞船、宝绮思、菲龙与定型图一致"),
 "6-39": (C+"6-39-f1.png", "菲龙想家；去掉了长笛（笛子到阿尔法才有，07 L4231–4270）"),
 "6-42a": (D+"6-42.t1.png", "广子跑来报信，菲龙拿着笛子"),
 "6-42b": (C+"6-42b-b1.png", "分步加人：宝绮思手按崔维兹肩头，两人与定型图一致"),
 "6-57b": (C+"6-57b-y1.png", "丹尼尔独自站在窗前，桌椅与同场其他格一致"),
 "6-62": (D+"6-62.t2.png", "裴洛拉特自荐，丹尼尔拒绝"),
 "6-71": (C+"6-71-g1b.png", "丹尼尔独自在月球大厅，与同场各格同一座大厅"),
 "6-64": (C+"6-64-y1.png", "神情豁然"),
}
if __name__ == "__main__":
    f = os.path.join(R, "panels/foundation/ep6-checks.json"); rec = json.load(open(f, encoding="utf-8"))
    for pid, (src, why) in PICK.items():
        shutil.copy(os.path.join(R, src), os.path.join(R, "panels/foundation/ep6", pid + ".png"))
        r = rec.setdefault(pid, {"tries": [], "llm": ""}); r.update(status="manual", manual="人眼看过：" + why, pick=src)
    json.dump(rec, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(PICK), "picks;", {k: sum(v["status"] == k for v in rec.values()) for k in ("pass", "manual", "fail")}, [k for k, v in rec.items() if v["status"] == "fail"])
