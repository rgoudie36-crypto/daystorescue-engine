"""Build episodes/ep05-andes.yaml from the verified script plus a per-line staging table."""
import re, yaml
from pathlib import Path
ROOT = Path("/home/user/daystorescue-engine")
txt = (ROOT / "episodes/ep05-andes-script.md").read_text().split("## Sources")[0]
lines, chapters = [], {}
for l in txt.splitlines():
    if l.startswith("## "):
        chapters[len(lines)] = l[3:]
    elif l.startswith("> "):
        lines.append(re.sub(r"\s*\[\d+\]", "", l[2:]).strip())

CH = {0: "Seventy-two days", 5: "Day 1: the flight", 13: "Day 1: the crash", 25: "Days 2–10: the first days",
      39: "Days 9–11: the decision", 56: "Day 17: the avalanche", 67: "Days 18–36: the society",
      77: "Days 24–48: the tail", 90: "Days 49–60: the last preparations", 97: "Days 61–63: the last expedition",
      109: "Days 64–69: down the valley", 116: "Days 69–70: the man across the river", 126: "Days 71–72: the helicopters",
      135: "After", 151: "What it comes down to"}

def day_of(i):
    table = [(5, 1), (25, 2), (30, 3), (32, 4), (33, 5), (34, 7), (35, 8), (36, 9), (39, 10), (50, 11), (56, 17), (66, 19),
             (67, 20), (69, 18), (70, 22), (73, 28), (76, 34), (77, 24), (79, 34), (80, 36), (83, 37), (84, 42), (85, 43),
             (86, 45), (87, 48), (88, 47), (89, 48), (90, 52), (93, 58), (94, 60), (97, 61), (102, 63), (109, 64), (111, 65),
             (112, 66), (113, 68), (114, 69), (119, 70), (126, 71), (133, 72), (135, None)]
    d = None
    for k, v in table:
        if i >= k:
            d = v
    return d if i >= 5 else None

def look_for(day):
    day = day or 1
    return round(min(1.0, day / 45), 2), round(min(0.8, day / 70), 2)  # beard, thin

LOOK = {"parrado": 1, "canessa": 0, "vizintin": 3, "harley": 6, "perez": 2, "nicolich": 5, "zerbino": 4}
def P(who, x, y, h, expr="neutral", face=1, day=None, **kw):
    beard, thin = look_for(day)
    a = {"x": x, "y": y, "h": h, "role": "passengers", "look": LOOK[who], "expr": expr, "face": face,
         "beard": beard, "thin": thin}
    a.update(kw)
    return a

def group(n, day, x0=260, dx=88, y0=660, h=170, pose="sit_floor", exprs=("tired", "worried"), **kw):
    beard, thin = look_for(day)
    c = {"count": n, "x0": x0, "dx": dx, "y0": y0, "h": h, "role": "passengers", "pose": pose, "exprs": list(exprs),
         "face_mode": "random", "jitter": 10, "beard": beard, "thin": thin}
    c.update(kw)
    return c

GOLD = [246, 190, 46]; REDC = [214, 64, 52]
def lab(text, y=110, color=None, fade=2.0, x=70, size=32, show=None):
    p = {"type": "label", "text": text, "x": x, "y": y, "size": size, "fade": fade}
    if color: p["color"] = color
    if show: p["show"] = show
    return p
def ttl(text, y=260, size=90, color=None, fade=0.6):
    p = {"type": "title", "text": text, "y": y, "size": size, "fade": fade}
    if color: p["color"] = color
    return p
SNOW = {"type": "snowfall", "n": 90, "wind": 20, "alpha": 170, "front": True}
BLIZ = {"type": "snowfall", "n": 320, "wind": 260, "alpha": 220, "size": 1.3, "front": True}
ZIN = {"zoom": [[0, 1.0], [10, 1.15]]}

S = {}  # per-line staging
S[0] = dict(plate="andes/wreck", camera={"zoom": [[0, 1.0], [9, 1.25]], "cx": 640, "cy": 400}, props=[SNOW])
S[1] = dict(plate="andes/interior_night", crowds=[group(9, 17, x0=300, dx=85, exprs=("tired", "worried", "scared"))],
            props=[SNOW | {"n": 40}, lab("−30 °C AT NIGHT", color=GOLD, fade=4.0)])
S[2] = dict(plate="andes/interior_night", dim=0.45, props=[ttl("THE SEARCH IS CALLED OFF", size=60)])
S[3] = dict(plate="andes/helicopters", props=[lab("72 DAYS · 16 SURVIVORS", color=GOLD, fade=2.0)])
S[4] = dict(plate="andes/wreck", dim=0.3, props=[ttl("72 DAYS", size=150, color=GOLD)])
S[5] = dict(plate="andes/mendoza", day_sub="OCTOBER 13, 1972", camera=ZIN)
S[6] = dict(plate="andes/mendoza", props=[lab("MENDOZA TO SANTIAGO", color=GOLD)])
S[7] = dict(plate="andes/rugby", crowds=[group(10, 1, pose="stand", x0=150, dx=100, y0=660, h=200, exprs=("happy", "neutral"))],
            props=[lab("OLD CHRISTIANS RUGBY CLUB", color=GOLD), lab("5 CREW · 40 PASSENGERS", y=175, fade=5.0)])
S[8] = dict(plate="andes/mendoza", props=[{"type": "rain", "n": 120, "slant": 0.15, "alpha": 90, "front": True}])
S[9] = dict(plate="andes/mendoza", camera={"zoom": [[0, 1.0], [4, 1.1]]})
S[10] = dict(plate="andes/mendoza", camera={"zoom": [[0, 1.0], [6, 1.12]]}, props=[lab("CHILEAN SEARCH PLANES: IN THE AIR WITHIN AN HOUR", fade=1.5)])
S[11] = dict(plate="andes/plane_cloud", camera=ZIN)
S[12] = dict(plate="andes/plane_cloud", camera={"zoom": [[0, 1.0], [9, 1.35]], "cy": 470, "shake": [[0, 0], [6, 4]]},
             props=[lab("THEY THINK THEY'VE CROSSED. THEY HAVEN'T.", color=REDC, fade=4.0)])
S[13] = dict(plate="andes/plane_cloud", camera={"shake": [[0, 16], [3, 10], [6, 0]]}, sfx=[{"type": "rumble", "at": 0, "dur": 5, "gain": 0.5}],
             props=[{"type": "debris", "start": 0.2, "dur": 1.4, "x0": 300, "x1": 1000, "n": 40, "front": True}])
S[14] = dict(plate="andes/plane_cloud", dim=0.4)
S[15] = dict(plate="andes/interior", actors=[P("parrado", 640, 1090, 780, "shock", -1, 1, shadow=False)],
             props=[lab("NANDO PARRADO", color=GOLD, x=860, y=140)])
S[16] = dict(plate="andes/wreck", camera={"shake": [[0, 8], [4, 0]], "zoom": [[0, 1.3], [8, 1.0]], "cx": 640, "cy": 420},
             sfx=[{"type": "rumble", "at": 0, "dur": 4, "gain": 0.4}], props=[{"type": "dust", "start": 0, "peak": 120, "gone": 5, "front": True}])
S[17] = dict(plate="andes/wreck", props=[lab("ARGENTINA · ~1 KM FROM CHILE", fade=1.0), lab("~3,600 M · ~12,000 FT", y=175, color=GOLD, fade=4.0)])
S[18] = dict(plate="andes/wreck", camera=ZIN, props=[lab("EL VALLE DE LAS LÁGRIMAS", color=GOLD, fade=4.0), lab("THE VALLEY OF TEARS", y=175, fade=6.5)])
S[19] = dict(plate="andes/wreck", dim=0.4, props=[ttl("12 DEAD · 33 ALIVE", size=80)])
S[20] = dict(plate="andes/interior", crowds=[group(4, 1, x0=320, dx=120, exprs=("tired",))],
             actors=[P("parrado", 900, 670, 200, "tired", -1, 1, pose="sit_floor")])
S[21] = dict(plate="andes/interior", actors=[P("canessa", 520, 680, 260, "determined", 1, 1), P("zerbino", 760, 685, 255, "determined", -1, 1)],
             crowds=[group(2, 1, x0=320, dx=600, exprs=("tired",))], props=[lab("ROBERTO CANESSA · GUSTAVO ZERBINO", color=GOLD), lab("MEDICAL STUDENTS", y=175, fade=3.0)])
S[22] = dict(plate="andes/interior", actors=[P("perez", 640, 690, 290, "determined", 1, 1)], props=[lab("MARCELO PÉREZ · CAPTAIN", color=GOLD)])
S[23] = dict(plate="andes/interior_night", dim=0.6, props=[SNOW | {"n": 30}])
S[24] = dict(plate="andes/interior", actors=[P("perez", 640, 1090, 780, "determined", 1, 2, shadow=False)],
             props=[lab("\"Our natural leader.\"", color=GOLD, fade=4.0)])
S[25] = dict(plate="andes/interior", crowds=[group(8, 2, exprs=("determined", "neutral"))])
S[26] = dict(plate="andes/melt", props=[lab("SEAT COVERS: BLANKETS", fade=0.5), lab("METAL SHEETS: MELTED SNOW", y=175, fade=4.5)])
S[27] = dict(plate="andes/interior", crowds=[group(6, 2, exprs=("worried",))], props=[lab("CHOCOLATE · MUSSELS · JAM · ALMONDS · WINE", size=28, fade=2.0)])
S[28] = dict(plate="andes/interior", actors=[P("parrado", 640, 1090, 780, "tired", 1, 3, shadow=False)], props=[lab("1 CHOCOLATE-COVERED PEANUT", color=GOLD, fade=4.0)])
S[29] = dict(plate="andes/interior_night", crowds=[group(6, 3, exprs=("worried", "neutral"), face_split=0.5)], props=[lab("A TRANSISTOR RADIO: LISTEN ONLY", fade=1.5)])
S[30] = dict(plate="andes/interior", crowds=[group(6, 3, exprs=("happy",))], props=[lab("RADIO: A SEARCH HAS BEGUN", color=GOLD, fade=1.0)])
S[31] = dict(plate="andes/interior_night", props=[lab("PAPER MONEY FOR FIRE", fade=1.0)], dim=[[0, 0.9], [5, 0.55]])
S[32] = dict(plate="andes/wreck", camera={"zoom": [[0, 1.0], [9, 1.2]]}, props=[lab("WHITE PLANE · WHITE SNOW", fade=4.0)])
S[33] = dict(plate="andes/climb", actors=[{"x": [[0, 300], [8, 700]], "y": [[0, 690], [8, 560]], "h": 160, "role": "passengers", "look": 4, "clip": "climb", "expr": "determined"},
                                         {"x": [[0, 180], [8, 560]], "y": [[0, 700], [8, 590]], "h": 150, "role": "passengers", "look": 5, "clip": "climb", "clip_offset": 0.4, "expr": "tired"}])
S[34] = dict(plate="andes/interior", actors=[P("canessa", 640, 1090, 780, "tired", -1, 7, shadow=False)])
S[35] = dict(plate="andes/wreck", dim=0.45, props=[ttl("SUSY PARRADO", size=70)])
S[36] = dict(plate="andes/interior", props=[{"type": "note_paper", "lines": ["The food isn't exactly plentiful,", "but it's enough to live on."], "y": 160}, lab("GUSTAVO NICOLICH, LETTER (translated)", y=620, size=26, fade=1.0)], dim=0.5)
S[37] = dict(plate="andes/tail", camera=ZIN, props=[lab("THE TAIL · THE BATTERIES · THE RADIO", fade=2.0)])
S[38] = dict(plate="andes/interior", crowds=[group(8, 9, exprs=("tired", "worried"))], props=[lab("THE FOOD RUNS OUT", color=REDC, fade=1.0)])
S[39] = dict(plate="andes/wreck", dim=0.45)
S[40] = dict(plate="andes/wreck", camera={"zoom": [[0, 1.0], [12, 1.3]]}, props=[SNOW])
S[41] = dict(plate="andes/interior", actors=[P("parrado", 640, 1090, 780, "determined", 1, 10, shadow=False)], props=[lab("\"This is the only way out.\"", color=GOLD, fade=2.0)])
S[42] = dict(plate="andes/interior", actors=[P("parrado", 640, 1090, 780, "worried", 1, 10, shadow=False)], props=[lab("\"The worst fear of a human being.\"", fade=3.0)])
S[43] = dict(plate="andes/interior", crowds=[group(9, 10, exprs=("worried", "determined", "scared"), face_mode="random")])
S[44] = dict(plate="andes/wreck", actors=[P("canessa", 640, 680, 230, "worried", 1, 10, pose="sit_floor")], props=[SNOW, lab("\"Each of us came to our own decision in our own time.\"", size=28, fade=5.0)])
S[45] = dict(plate="andes/interior", crowds=[group(9, 10, exprs=("determined",))], props=[lab("THE PACT", color=GOLD, fade=1.0)])
S[46] = dict(plate="andes/interior", actors=[P("canessa", 640, 1090, 780, "determined", 1, 10, shadow=False)], props=[lab("\"It was irreversible.\"", color=GOLD, fade=4.0)])
S[47] = dict(plate="andes/interior_night", crowds=[group(1, 10, x0=640, exprs=("tired",))], props=[lab("NUMA TURCATTI", fade=2.0)])
S[48] = dict(plate="andes/interior_night", dim=0.45, props=[ttl("SOME COMPARED IT TO COMMUNION", size=56)])
S[49] = dict(plate="andes/interior_night", dim=0.5)
S[50] = dict(plate="andes/interior", crowds=[group(9, 11, exprs=("neutral", "worried"), face_split=0.5)])
S[51] = dict(plate="andes/interior", dim=0.4, props=[ttl("SEARCH CALLED OFF", size=80, color=REDC, fade=0.3)])
S[52] = dict(plate="andes/interior", crowds=[group(9, 11, exprs=("scared", "tired"))])
S[53] = dict(plate="andes/interior", actors=[P("parrado", 640, 1090, 780, "tired", 1, 11, shadow=False)], props=[lab("\"I knew we were dead.\"", color=GOLD, fade=4.0)])
S[54] = dict(plate="andes/interior", actors=[P("perez", 640, 690, 290, "tired", -1, 11)])
S[55] = dict(plate="andes/interior", actors=[P("nicolich", 640, 690, 290, "determined", 1, 11)], props=[lab("GUSTAVO NICOLICH", color=GOLD), lab("IT MEANS WE'LL GET OUT ON OUR OWN", y=175, size=28, fade=4.0)])
S[56] = dict(plate="andes/interior_night", day_sub="OCTOBER 29, 1972", crowds=[group(10, 17, exprs=("tired",))])
S[57] = dict(plate="andes/avalanche", camera={"shake": [[0, 14], [4, 10], [7, 2]]}, sfx=[{"type": "rumble", "at": 0, "dur": 7, "gain": 0.6}], props=[BLIZ])
S[58] = dict(plate="andes/buried", camera={"shake": [[0, 6], [3, 0]]}, props=[lab("EVERYONE ON THE FLOOR IS BURIED", color=REDC, fade=1.0)])
S[59] = dict(plate="andes/buried", actors=[P("harley", 640, [[0, 760], [3, 640]], 280, "shock", 1, 17, shadow=False)],
             props=[lab("ROY HARLEY", color=GOLD)], camera={"shake": [[5, 0], [5.5, 10], [8, 0]]})
S[60] = dict(plate="andes/buried", actors=[P("harley", 640, 640, 280, "determined", 1, 17, clip="crouch", shadow=False)])
S[61] = dict(plate="andes/buried", actors=[P("vizintin", 640, 650, 280, "determined", -1, 17, clip="crouch", shadow=False)], props=[lab("ANTONIO VIZINTÍN", color=GOLD)])
S[62] = dict(plate="andes/buried", dim=0.4, props=[lab("\"I nearly gave up.\"", color=GOLD, fade=5.0), lab("ROBERTO CANESSA", y=175, fade=1.0)])
S[63] = dict(plate="andes/buried", dim=0.5, props=[ttl("\"I couldn't move… but I could breathe.\"", size=50)])
S[64] = dict(plate="andes/wreck", dim=0.4, props=[ttl("8 DEAD", size=110, color=REDC), ttl("including Marcelo Pérez and Gustavo Nicolich", y=380, size=34, fade=3.0)])
S[65] = dict(plate="andes/blizzard", props=[BLIZ])
S[66] = dict(plate="andes/blizzard", dim=0.4, props=[ttl("19 LEFT", size=110, color=GOLD)])
S[67] = dict(plate="andes/wreck", crowds=[group(5, 20, pose="stand", clip="crouch", x0=300, dx=150, y0=680, h=210, exprs=("determined", "tired"))])
S[68] = dict(plate="andes/wreck", dim=0.55, props=[SNOW])
S[69] = dict(plate="andes/interior", crowds=[group(8, 19, exprs=("happy", "tired"))], props=[lab("NUMA TURCATTI'S BIRTHDAY", color=GOLD, fade=4.0)])
S[70] = dict(plate="andes/interior", crowds=[group(3, 22, pose="stand", x0=420, dx=200, y0=690, h=270, exprs=("determined",), face_mode="none", face_split=1)],
             props=[lab("DANIEL FERNÁNDEZ · EDUARDO & FITO STRAUCH", size=28, color=GOLD, fade=3.0)])
S[71] = dict(plate="andes/interior", crowds=[group(9, 24, exprs=("determined", "neutral"))])
S[72] = dict(plate="andes/interior_night", crowds=[group(6, 26, exprs=("neutral",), face_split=0.5)], props=[lab("RADIO MONTEVIDEO", fade=2.0)])
S[73] = dict(plate="andes/interior_night", crowds=[group(9, 28, x0=330, dx=60, exprs=("tired",))], props=[lab("\"The only way was to hold each other.\" (translated)", size=28, fade=4.0)])
S[74] = dict(plate="andes/melt", camera=ZIN, props=[lab("BLINDING SUN BY DAY · −30 °C BY NIGHT", size=28, fade=3.0)])
S[75] = dict(plate="andes/wreck", actors=[P("parrado", 460, 690, 250, "determined", 1, 30), P("canessa", 640, 690, 250, "determined", 1, 30), P("vizintin", 820, 690, 250, "determined", 1, 30)],
             props=[lab("THE EXPEDITIONARIES", color=GOLD)])
S[76] = dict(plate="andes/interior_night", dim=0.5, props=[ttl("ONE MORE DIES OF HIS WOUNDS", size=60)])
S[77] = dict(plate="andes/tail", camera=ZIN, props=[lab("THE TAIL · THE BATTERIES", color=GOLD)])
S[78] = dict(plate="andes/valley_down", actors=[{"x": [[0, 200], [8, 700]], "y": 690, "h": 200, "role": "passengers", "look": 6, "clip": "walk", "expr": "determined", "beard": 0.5, "thin": 0.35},
                                                {"x": [[0, 60], [8, 560]], "y": 700, "h": 200, "role": "passengers", "look": 3, "clip": "walk", "clip_offset": 0.4, "expr": "tired", "beard": 0.5, "thin": 0.35}])
S[79] = dict(plate="andes/blizzard", props=[BLIZ])
S[80] = dict(plate="andes/tail", actors=[P("parrado", 330, 690, 220, "shock", 1, 36), P("canessa", 470, 695, 220, "happy", 1, 36), P("vizintin", 610, 700, 220, "shock", 1, 36)])
S[81] = dict(plate="andes/tail", actors=[P("vizintin", 640, 1090, 780, "happy", 1, 36, shadow=False)], props=[lab("\"I smelled my own scent. It took me home.\" (translated)", size=28, color=GOLD, fade=3.0)])
S[82] = dict(plate="andes/tail_inside", props=[lab("THE BATTERIES: TOO HEAVY", color=REDC, fade=2.0)])
S[83] = dict(plate="andes/interior_night", dim=0.5, props=[ttl("ANOTHER DIES OF HIS WOUNDS", size=60)])
S[84] = dict(plate="andes/interior", actors=[P("canessa", 520, 690, 260, "determined", 1, 42, clip="crouch"), P("parrado", 760, 690, 260, "determined", -1, 42, clip="crouch")], props=[lab("THE RADIO", color=GOLD)])
S[85] = dict(plate="andes/tail_inside", actors=[P("harley", 640, 1090, 780, "worried", -1, 43, shadow=False)], props=[lab("\"I knew nothing about that radio.\" (translated)", color=GOLD, fade=4.0)])
S[86] = dict(plate="andes/tail_inside", actors=[P("harley", 560, 690, 250, "worried", 1, 45, clip="crouch"), P("canessa", 800, 690, 250, "tired", -1, 45)])
S[87] = dict(plate="andes/tail_inside", dim=0.45, props=[ttl("THE RADIO NEVER WORKED", size=64)])
S[88] = dict(plate="andes/tail_inside", props=[lab("RADIO: THE SEARCH WILL RESUME", color=GOLD, fade=4.0)])
S[89] = dict(plate="andes/climb", actors=[{"x": [[0, 300 - 130 * k], [8, 760 - 130 * k]], "y": [[0, 690 + 8 * k], [8, 580 + 30 * k]], "h": 170, "role": "passengers", "look": i, "clip": "climb", "clip_offset": 0.3 * k, "expr": "tired", "beard": 0.9, "thin": 0.6} for k, i in enumerate((1, 0, 3, 6))])
S[90] = dict(plate="andes/wreck", dim=0.4, props=[ttl("SOMEONE HAS TO WALK OUT", size=64)])
S[91] = dict(plate="andes/interior", crowds=[group(5, 52, x0=360, dx=140, exprs=("determined",))], props=[lab("A SLEEPING BAG FROM THE PLANE'S INSULATION", size=28, fade=2.0)])
S[92] = dict(plate="andes/rock_night", props=[SNOW])
S[93] = dict(plate="andes/interior", actors=[P("parrado", 640, 690, 290, "happy", 1, 58)], props=[lab("A CIGAR FROM THE TAIL", color=GOLD, fade=3.0)])
S[94] = dict(plate="andes/cross", camera=ZIN)
S[95] = dict(plate="andes/interior_night", dim=0.5, props=[ttl("NUMA TURCATTI", size=70), ttl("the last of the 29 to die", y=380, size=34, fade=3.0)])
S[96] = dict(plate="andes/wreck", dim=0.35, props=[ttl("16", size=200, color=GOLD)])
S[97] = dict(plate="andes/wreck", day_sub="DECEMBER 12, 1972", crowds=[group(6, 61, pose="stand", x0=150, dx=100, y0=690, h=200, exprs=("worried",), face_split=1)])
S[98] = dict(plate="andes/climb", actors=[{"x": [[0, 300 - 120 * k], [10, 740 - 120 * k]], "y": [[0, 690 + 8 * k], [10, 570 + 30 * k]], "h": 170, "role": "passengers", "look": LOOK[w], "clip": "climb", "clip_offset": 0.35 * k, "expr": "determined", "beard": 1.0, "thin": 0.7} for k, w in enumerate(("parrado", "canessa", "vizintin"))])
S[99] = dict(plate="andes/climb", dim=0.45, props=[ttl("\"A kamikaze expedition.\"", size=60)])
S[100] = dict(plate="andes/climb", camera={"zoom": [[0, 1.0], [10, 1.25]], "cy": 300}, props=[lab("A MOUNTAIN OVER 4,000 M", color=GOLD, fade=4.0)])
S[101] = dict(plate="andes/rock_night", props=[SNOW | {"n": 50}])
S[102] = dict(plate="andes/summit", actors=[P("parrado", 760, 690, 280, "determined", -1, 63)])
S[103] = dict(plate="andes/summit", dim=0.5, props=[ttl("WHAT HE HOPED TO SEE:", y=200, size=44, fade=1.0), ttl("GREEN VALLEYS. FARMS. A WAY DOWN.", y=280, size=50, fade=1.0)])
S[104] = dict(plate="andes/summit", camera={"zoom": [[0, 1.25], [8, 1.0]]})
S[105] = dict(plate="andes/summit", actors=[P("parrado", 640, 1090, 780, "shock", -1, 63, shadow=False)], props=[lab("\"We thought we were five kilometres away; we were 80.\"", size=28, color=GOLD, fade=3.0)])
S[106] = dict(plate="andes/summit", actors=[P("vizintin", 520, 690, 250, "worried", 1, 63), P("parrado", 720, 690, 250, "determined", -1, 63), P("canessa", 860, 695, 250, "tired", -1, 63)])
S[107] = dict(plate="andes/valley_down", actors=[P("parrado", [[0, 640], [8, 760]], [[0, 640], [8, 560]], [[0, 180], [8, 120]], "determined", 1, 63, clip="walk"),
                                                 P("canessa", [[0, 540], [8, 690]], [[0, 650], [8, 565]], [[0, 175], [8, 118]], "tired", 1, 63, clip="walk", clip_offset=0.4)])
S[108] = dict(plate="andes/summit", actors=[P("canessa", 640, 1090, 780, "worried", 1, 63, shadow=False)], props=[lab("\"Now, let's go die together.\"", color=GOLD, fade=6.0)])
S[109] = dict(plate="andes/climb", camera={"zoom": [[0, 1.2], [6, 1.0]]})
S[110] = dict(plate="andes/wreck", crowds=[group(5, 64, pose="stand", x0=200, dx=110, y0=690, h=200, exprs=("shock",), face_split=1)])
S[111] = dict(plate="andes/valley_down", actors=[P("parrado", [[0, 200], [10, 640]], 690, 210, "determined", 1, 65, clip="walk"), P("canessa", [[0, 60], [10, 500]], 700, 205, "tired", 1, 65, clip="walk", clip_offset=0.5)])
S[112] = dict(plate="andes/moss", camera=ZIN, props=[lab("THE FIRST GREEN", color=GOLD, fade=3.0)])
S[113] = dict(plate="andes/chile_valley", camera={"zoom": [[0, 1.0], [12, 1.3]], "cx": 520, "cy": 520},
              props=[lab("A RIVER · COWS · A TIN CAN · A HORSESHOE", size=28, fade=3.0)])
S[114] = dict(plate="andes/chile_valley", actors=[P("parrado", [[0, 200], [8, 560]], 690, 230, "determined", 1, 69, clip="walk"), P("canessa", [[0, 80], [8, 420]], 700, 220, "tired", 1, 69, clip="walk", clip_speed=0.7)])
S[115] = dict(plate="andes/valley_down", dim=0.45, props=[ttl("37+ MILES IN 10 DAYS", size=70, color=GOLD)])
S[116] = dict(plate="andes/river", actors=[P("parrado", 340, 700, 230, "shock", 1, 69), P("canessa", 200, 705, 220, "tired", 1, 69),
                                            {"x": 1000, "y": 470, "h": 120, "role": "arriero", "expr": "shock", "face": -1}])
S[117] = dict(plate="andes/river", actors=[{"x": 640, "y": 1090, "h": 780, "role": "arriero", "expr": "neutral", "face": -1, "shadow": False}], props=[lab("SERGIO CATALÁN · ARRIERO", color=GOLD, x=70)])
S[118] = dict(plate="andes/river", props=[ttl("\"¡Mañana!\"", y=180, size=90, color=GOLD)], actors=[{"x": 1000, "y": 470, "h": 120, "role": "arriero", "expr": "neutral", "face": -1}])
S[119] = dict(plate="andes/river", actors=[P("parrado", 340, 700, 230, "happy", 1, 70), {"x": 1000, "y": 470, "h": 120, "role": "arriero", "expr": "determined", "face": -1}])
S[120] = dict(plate="andes/river", dim=0.4, props=[{"type": "note_paper", "lines": ["Vengo de un avión que", "cayó en las montañas…"], "y": 140}])
S[121] = dict(plate="andes/river", actors=[P("parrado", 340, 700, 230, "determined", 1, 70), {"x": 1000, "y": 470, "h": 120, "role": "arriero", "expr": "shock", "face": -1}])
S[122] = dict(plate="andes/police", actors=[{"x": [[0, 1400], [8, 900]], "y": 690, "h": 240, "role": "arriero", "clip": "walk", "expr": "determined", "face": -1}],
              props=[lab("BREAD ACROSS THE RIVER", fade=0.5), lab("A RIDE OF MANY HOURS", y=175, color=GOLD, fade=4.0)])
S[123] = dict(plate="andes/police", actors=[{"x": 760, "y": 690, "h": 260, "role": "arriero", "expr": "determined", "face": -1},
                                             {"x": 480, "y": 690, "h": 260, "role": "soldier", "expr": [[0, "neutral"], [4, "shock"]], "face": 1, "lamp": False}])
S[124] = dict(plate="andes/police", props=[lab("3 HELICOPTERS REQUESTED", color=GOLD, fade=1.5)])
S[125] = dict(plate="andes/interior", crowds=[group(9, 70, exprs=("happy", "shock"), face_split=0.5)], props=[lab("RADIO: TWO SURVIVORS FOUND", color=GOLD, fade=4.0)])
S[126] = dict(plate="andes/helicopters", day_sub="DECEMBER 22, 1972", camera=ZIN)
S[127] = dict(plate="andes/helicopters", actors=[P("parrado", 640, 1090, 780, "determined", 1, 71, shadow=False)])
S[128] = dict(plate="andes/helicopters", props=[{"type": "snowfall", "n": 60, "wind": 10, "alpha": 90, "front": True}], dim=[[0, 0.6], [6, 1.0]])
S[129] = dict(plate="andes/heli_glacier", crowds=[group(6, 71, pose="stand", x0=420, dx=90, y0=690, h=200, exprs=("happy",), face_split=0.4)])
S[130] = dict(plate="andes/wreck_night" if False else "andes/wreck", dim=0.55, crowds=[group(8, 71, x0=300, dx=90, y0=690, h=180, exprs=("happy", "tired"))])
S[131] = dict(plate="andes/hospital", actors=[P("parrado", 640, 1090, 780, "happy", 1, 71, shadow=False)], props=[ttl("\"I'm alive. I'm alive. I'm alive.\"", y=110, size=50, color=GOLD, fade=2.0)])
S[132] = dict(plate="andes/hospital", actors=[P("parrado", 520, 700, 270, "happy", 1, 71), {"x": 720, "y": 700, "h": 280, "role": "family", "look": 2, "expr": "happy", "face": -1, "mustache": True},
                                               {"x": 860, "y": 705, "h": 250, "role": "girl2", "expr": "happy", "face": -1}])
S[133] = dict(plate="andes/heli_glacier", crowds=[group(8, 72, pose="stand", x0=380, dx=80, y0=690, h=195, exprs=("happy",), face_split=0.5)])
S[134] = dict(plate="andes/helicopters", dim=0.4, props=[ttl("16 RESCUED", size=110, color=GOLD)])
S[135] = dict(plate="andes/newspapers", dim=0.55)
S[136] = dict(plate="andes/newspapers", dim=0.45, props=[lab("DEC 24: RUMOURS", fade=0.5), lab("DEC 26: CONFIRMED", y=175, color=GOLD, fade=0.5, show=[[0, False], [3.5, True]])])
S[137] = dict(plate="andes/newspapers", dim=0.4, props=[ttl("\"Confidential report reveals cannibalism", y=230, size=44), ttl("at 4,000 metres\" (translated)", y=300, size=44, fade=1.2), ttl("LA TERCERA, CHILE, DECEMBER 1972", y=400, size=30, color=GOLD, fade=2.5)])
S[138] = dict(plate="andes/press", crowds=[group(6, 72, pose="stand", x0=330, dx=120, y0=700, h=230, exprs=("neutral", "determined"), face_split=0.5)],
              props=[lab("PANCHO DELGADO: LIKE THE LAST SUPPER", size=30, color=GOLD, fade=6.0)])
S[139] = dict(plate="andes/church", props=[lab("\"Justified under the circumstances.\"", size=30, fade=3.0), lab("TIME, JANUARY 1973", y=175, fade=4.0)])
S[140] = dict(plate="andes/church", camera=ZIN, props=[lab("\"…the love and understanding we are capable of giving them.\"", size=26, fade=8.0)])
S[141] = dict(plate="andes/church", actors=[P("canessa", 640, 1090, 780, "neutral", 1, 72, shadow=False, beard=0.0, thin=0.1)], props=[lab("\"They cared about life.\"", color=GOLD, fade=8.0)])
S[142] = dict(plate="andes/police", props=[lab("\"You were the first Chileans they made contact with.\" (translated)", size=26, color=GOLD, fade=4.0), lab("SALVADOR ALLENDE, DEC 1972", y=175, fade=5.0)])
S[143] = dict(plate="andes/memorial", camera=ZIN)
S[144] = dict(plate="andes/hospital", actors=[P("canessa", 640, 700, 290, "happy", 1, 72, beard=0.0, thin=0.0, role="doctor")], props=[lab("\"My revenge on death.\"", color=GOLD, fade=3.0)])
S[145] = dict(plate="andes/press", dim=0.55)
S[146] = dict(plate="andes/press", props=[lab("\"Surrounded by journalists everywhere we went.\"", size=28, fade=2.0)])
S[147] = dict(plate="andes/rugby", actors=[{"x": 760, "y": 700, "h": 270, "role": "arriero", "expr": "happy", "face": -1, "beard": 0.3},
                                            P("parrado", 520, 700, 270, "happy", 1, 72, beard=0.0, thin=0.0)], props=[lab("2007: MONTEVIDEO", fade=4.0)])
S[148] = dict(plate="andes/river", dim=0.45, props=[ttl("SERGIO CATALÁN", size=70), ttl("died 2020, aged 91", y=370, size=40, color=GOLD, fade=2.0)])
S[149] = dict(plate="andes/press", dim=0.5, props=[ttl("SOCIETY OF THE SNOW · 2023", size=56), ttl("2 OSCAR NOMINATIONS", y=360, size=38, color=GOLD, fade=3.0)])
S[150] = dict(plate="andes/memorial", dim=0.6)
S[151] = dict(plate="andes/wreck", dim=0.4, props=[ttl("45 ON BOARD · 29 DIED", size=70)])
S[152] = dict(plate="andes/wreck", crowds=[group(16, 72, pose="stand", cols=8, x0=250, dx=110, y0=600, dy=90, h=170, exprs=("neutral", "happy"), face_split=0.5)])
S[153] = dict(plate="andes/helicopters", camera=ZIN)
S[154] = dict(plate="andes/wreck", dim=0.3, props=[ttl("DAY 72", size=120)])

shots = []
max_day = 0
for i, line in enumerate(lines):
    s = {"line": line}
    if i in CH:
        s["chapter"] = CH[i]
    spec = dict(S.get(i, {"plate": "andes/wreck"}))
    sub = spec.pop("day_sub", None)
    s.update(spec)
    d = day_of(i)
    if d:
        s["day"] = d
        if d < max_day:  # a scene that steps back in time: say so, never let the counter just run backwards
            s["day_sub"] = "LOOKING BACK"
            for pr in s.get("props", []):  # the tag sits under the day badge: move labels clear of it
                if pr.get("type") == "label" and pr.get("y", 0) < 260:
                    pr["y"] = pr["y"] + 60
        elif sub:
            s["day_sub"] = sub
        max_day = max(max_day, d)
    shots.append(s)
shots.append({"hold": 4, "plate": "andes/summit", "dim": 0.22, "props": [
    {"type": "title", "text": "DAY COUNT FILES", "y": 230, "size": 90},
    {"type": "title", "text": "Real survival stories, told one day at a time.", "y": 360, "size": 34, "color": GOLD},
    {"type": "title", "text": "@DayCountFiles", "y": 440, "size": 54}]})
head = """# Episode 5: the 1972 Andes crash (Uruguayan Air Force Flight 571, 13 Oct - 23 Dec 1972).
# Narration and sources: episodes/ep05-andes-script.md. Generated by a staging table; edit the table, not this file.
# Day counting: 13 October is DAY 1; the last survivors are flown out on DAY 72.
# Eating the dead is never shown: faces, snow and words only.
"""
doc = {"title": "Andes Plane Crash: 16 Survived 72 Days", "thumbnail_text": "DAY 11 / SEARCH CALLED OFF", "voice": {"engine": "kokoro", "name": "am_michael", "speed": 0.9},
       "music": {"generate": "ambient", "gain": 0.1}, "lead": 0.6, "gap": 0.6, "shots": shots}
out = ROOT / "episodes/ep05-andes.yaml"
out.write_text(head + yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=200))
print(len(lines), "lines ->", out)
