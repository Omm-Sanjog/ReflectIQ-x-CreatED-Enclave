import os
"""SHARD v7 main board - KiCad 7, Ø73 round, 2-layer, all through-hole.
Coordinates: mm, origin = device axis, +x right (ESP32 USB-C), +y up (key-ring hook). KiCad y is flipped."""
import math, os, sys, json
import pcbnew as pn
from shapely.geometry import Point, box as sbox
from shapely import affinity
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from shapely.geometry import Polygon as SPoly
from shapely.geometry.polygon import orient

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kicad"); os.makedirs(OUT, exist_ok=True)
P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")))
CX, CY = 100.0, 100.0
mm = pn.FromMM
def V(x, y): return pn.VECTOR2I(mm(CX + x), mm(CY - y))

board = pn.BOARD()
board.SetCopperLayerCount(2)
ds = board.GetDesignSettings()
ds.SetCopperLayerCount(2)
ds.SetBoardThickness(mm(1.6))
ds.m_TrackMinWidth = mm(0.25); ds.m_MinClearance = mm(0.25); ds.m_ViasMinSize = mm(0.6); ds.m_HoleClearance = mm(0.3)
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetTrackWidth(mm(0.5)); nc.SetClearance(mm(0.3)); nc.SetViaDiameter(mm(0.9)); nc.SetViaDrill(mm(0.45))
tb = board.GetTitleBlock()
tb.SetTitle("SHARD ReflectIQ beacon - main board (modular)"); tb.SetRevision("3.1"); tb.SetDate("2026-12-17"); tb.SetCompany("CreatED")

nets = {}
def net(n):
    if not n: return None
    if n not in nets:
        x = pn.NETINFO_ITEM(board, n); board.Add(x); nets[n] = x
    return nets[n]

# ---------- outline: Ø73 circle with the rocker notch (lower right) ----------
R_PCB = P["PCB_R"]
rot = P["ROCK_ROT"]
notch = affinity.rotate(sbox(-7.5, -35.25 - 7.25, 7.5, -35.25 + 7.25), rot, origin=(0, 0))

LEDGE_ANG = [52.0, 128.0, 270.0]                  # ring ledges in the body; PCB has matching notches so it slides past
def ledge_notch(a, half=8.0, r0=32.6, r1=40.0):
    from shapely.geometry import Polygon as _P
    import math as _m
    pts = [(r0 * _m.cos(_m.radians(a + half * k / 12)), r0 * _m.sin(_m.radians(a + half * k / 12))) for k in range(-12, 13)]
    pts += [(r1 * _m.cos(_m.radians(a - half * k / 12)), r1 * _m.sin(_m.radians(a - half * k / 12))) for k in range(-12, 13)]
    return _P(pts)
outline = Point(0, 0).buffer(R_PCB, 256).difference(notch)
for _a in LEDGE_ANG: outline = outline.difference(ledge_notch(_a))
pts = list(outline.exterior.coords)
for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
    s = pn.PCB_SHAPE(board); s.SetShape(pn.SHAPE_T_SEGMENT); s.SetLayer(pn.Edge_Cuts); s.SetWidth(mm(0.1))
    s.SetStart(V(x0, y0)); s.SetEnd(V(x1, y1)); board.Add(s)

# ---------- footprint helpers ----------
def new_fp(ref, value, x, y):
    fp = pn.FOOTPRINT(board); fp.SetReference(ref); fp.SetValue(value)
    fp.Reference().SetLayer(pn.F_SilkS); fp.Value().SetLayer(pn.F_Fab)
    for t in (fp.Reference(), fp.Value()):
        t.SetTextSize(pn.VECTOR2I(mm(0.9), mm(0.9))); t.SetTextThickness(mm(0.15))
    fp.SetAttributes(pn.FP_THROUGH_HOLE); board.Add(fp); fp.SetPosition(V(x, y)); fp._w = (x, y)
    return fp
def lpos(fp, dx, dy): return V(fp._w[0] + dx, fp._w[1] + dy)
def pad(fp, num, dx, dy, drill, size, shape="circle", netname=None, oval=None):
    p = pn.PAD(fp); p.SetNumber(str(num)); p.SetAttribute(pn.PAD_ATTRIB_PTH); p.SetLayerSet(pn.PAD.PTHMask())
    p.SetShape({"rect": pn.PAD_SHAPE_RECT, "oval": pn.PAD_SHAPE_OVAL}.get(shape, pn.PAD_SHAPE_CIRCLE))
    sx, sy = (size, size) if oval is None else oval
    p.SetSize(pn.VECTOR2I(mm(sx), mm(sy))); p.SetDrillSize(pn.VECTOR2I(mm(drill), mm(drill)))
    fp.Add(p); p.SetPosition(lpos(fp, dx, dy)); p.SetLocalCoord()
    if net(netname) is not None: p.SetNet(net(netname))
    return p
def npth(fp, dx, dy, d, slot=None):
    p = pn.PAD(fp); p.SetNumber(""); p.SetAttribute(pn.PAD_ATTRIB_NPTH); p.SetLayerSet(pn.PAD.UnplatedHoleMask())
    if slot:
        p.SetShape(pn.PAD_SHAPE_OVAL); p.SetSize(pn.VECTOR2I(mm(slot[0]), mm(slot[1])))
        p.SetDrillShape(pn.PAD_DRILL_SHAPE_OBLONG); p.SetDrillSize(pn.VECTOR2I(mm(slot[0]), mm(slot[1])))
    else:
        p.SetShape(pn.PAD_SHAPE_CIRCLE); p.SetSize(pn.VECTOR2I(mm(d), mm(d))); p.SetDrillSize(pn.VECTOR2I(mm(d), mm(d)))
    fp.Add(p); p.SetPosition(lpos(fp, dx, dy)); p.SetLocalCoord()
def shape(fp, kind, layer, a, b, width=0.15):
    s = pn.FP_SHAPE(fp); s.SetShape(kind); s.SetLayer(layer); s.SetWidth(mm(width)); fp.Add(s)
    s.SetStart(lpos(fp, *a)); s.SetEnd(lpos(fp, *b)); s.SetLocalCoord()
def rect(fp, layer, w, h, dx=0, dy=0, width=0.15): shape(fp, pn.SHAPE_T_RECT, layer, (dx - w / 2, dy + h / 2), (dx + w / 2, dy - h / 2), width)
def circ(fp, layer, r, dx=0, dy=0, width=0.15): shape(fp, pn.SHAPE_T_CIRCLE, layer, (dx, dy), (dx + r, dy), width)
def body_box(fp, w, h, dx=0, dy=0, silk=True):
    rect(fp, pn.F_Fab, w, h, dx, dy, 0.1); rect(fp, pn.F_CrtYd, w + 0.5, h + 0.5, dx, dy, 0.05)
    if silk: rect(fp, pn.F_SilkS, w, h, dx, dy)
def ref_at(fp, dx, dy, hide=False):
    fp.Reference().SetPosition(lpos(fp, dx, dy)); fp.Value().SetPosition(lpos(fp, dx, dy - 1.3)); fp.Reference().SetVisible(not hide)
def text(s, x, y, size=1.0, layer=pn.F_SilkS, angle=0):
    t = pn.PCB_TEXT(board); t.SetText(s); t.SetLayer(layer); t.SetTextSize(pn.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(size * 0.16)); t.SetPosition(V(x, y)); t.SetTextAngleDegrees(angle); board.Add(t)


# ================= v3.0 parts =================
# U1 ESP32-S3 Super Mini (23.5 x 18 mm, 2 x 9 pins) on female berg strips, USB-C to the +x wall
ESP_X = 35.5 - 11.75
ROW_PWR = ["5V", "GND", "3V3", "IO13", "IO12", "IO11", "IO10", "IO9", "IO8"]      # -y row, USB end first
ROW_IO = ["TX", "RX", "IO1", "IO2", "IO3", "IO4", "IO5", "IO6", "IO7"]            # +y row, USB end first
ESP_NET = {"5V": "VSYS", "GND": "GND", "3V3": "+3V3", "IO4": "DIN_MCU", "IO5": "LDR", "IO7": "LED_MCU"}
u1 = new_fp("U1", "ESP32-S3 Super Mini (on 2 x 9 female berg strips)", ESP_X, 0)
for k, n in enumerate(ROW_PWR):
    pad(u1, k + 1, 10.16 - 2.54 * k, -7.62, 1.0, 1.7, "rect" if k == 0 else "circle", ESP_NET.get(n))
for k, n in enumerate(ROW_IO):
    pad(u1, k + 10, 10.16 - 2.54 * k, 7.62, 1.0, 1.7, "circle", ESP_NET.get(n))
body_box(u1, 23.5, 18.0, silk=False); rect(u1, pn.F_SilkS, 0.5, 9.0, 11.75 - 0.25, 0)
for k, n in enumerate(ROW_PWR): text(n, ESP_X + 10.16 - 2.54 * k, -4.4, 0.8, angle=90)
for k, n in enumerate(ROW_IO): text(n, ESP_X + 10.16 - 2.54 * k, 4.4, 0.8, angle=90)
text("ESP32-S3 SUPER MINI", ESP_X - 1.5, 0, 0.8)
ref_at(u1, -6, 1.6, hide=True)

# U2 Type-C 5V 2A charge + boost module (exact footprint from the supplied STEP)
MOD = {"K": (-7.85, -11.54, None), "B+": (-1.95, -13.21, "BAT+"), "B-": (4.25, -13.31, "BAT-"),
       "OUT-": (-7.40, 6.46, "GND"), "5V": (-7.39, 0.74, "5V_OUT")}
MX0, MY0 = -21.96, 0.15
u2 = new_fp("U2", "Type-C 5V 2A charge+boost module", MX0, MY0)
for name, (xs, zs, nn) in MOD.items():
    x, y = -zs - 23.83, 1.12 - xs
    pad(u2, name, x - MX0, y - MY0, 1.0, 1.8, "rect" if name == "5V" else "circle", nn)
    MOD[name] = (x, y, nn)
bx0, bx1, by0, by1 = -34.56, -9.36, -9.85, 10.15
for L, w in ((pn.F_Fab, 0.1), (pn.F_SilkS, 0.15)):
    rect(u2, L, bx1 - bx0, by1 - by0, (bx0 + bx1) / 2 - MX0, (by0 + by1) / 2 - MY0, w)
rect(u2, pn.F_CrtYd, bx1 - bx0 + 0.5, by1 - by0 + 0.5, (bx0 + bx1) / 2 - MX0, (by0 + by1) / 2 - MY0, 0.05)
rect(u2, pn.F_SilkS, 7.0, 9.2, -35.5 + 3.5 - MX0, 0 - MY0, 0.15)
ref_at(u2, 0, -4.0)
for name, dx, dy in (("K", 0, -1.7), ("B+", -2.3, 0), ("B-", -2.3, 0), ("OUT-", 0, -1.9), ("5V", 0, -1.9)):
    x, y, _ = MOD[name]; text(name if name != "OUT-" else "GND", x + dx, y + dy, 0.8)
text("CHARGE + BOOST", -20.5, 2.0, 0.8); text("MODULE on", -20.5, 0.5, 0.8); text("3 mm spacer", -20.5, -1.0, 0.8)
text("USB-C", -30.0, -5.6, 0.8)

# JST-XH 2.50 mm headers (standard B2B/B3B-XH-A)
def xh(ref, val, x, y, nets_, up=True):
    n = len(nets_); fp = new_fp(ref, val, x, y)
    xs = [(-(n - 1) / 2 + i) * 2.5 for i in range(n)]
    for i, nn in enumerate(nets_):
        pad(fp, i + 1, xs[i], 0, 0.95, 1.7, "rect" if i == 0 else "circle", nn)
    a_, b_ = (3.4, 2.35) if up else (2.35, 3.4)
    w = (n - 1) * 2.5 + 4.9; cy = (a_ - b_) / 2
    body_box(fp, w, a_ + b_, 0, cy)
    yl = cy + (a_ + b_) / 2 * (1 if up else -1) - 0.6 * (1 if up else -1)
    shape(fp, pn.SHAPE_T_SEGMENT, pn.F_SilkS, (-w / 2 + 0.6, yl), (w / 2 - 0.6, yl))
    ref_at(fp, 0, 0, hide=True)
    return fp
xh("J2", "JST-XH 2p  ROCKER SWITCH", 28.5, -12.5, ["5V_OUT", "VSYS"], up=False)
xh("J3", "JST-XH 3p  LED RING", 0.0, -28.5, ["VSYS", "DIN", "GND"], up=True)
xh("J4", "JST-XH 2p  LDR (raw 2-pin)", 17.0, 13.0, ["+3V3", "LDR"], up=True)

# J1 battery: 2-pin 5.08 mm screw terminal (KF301 / PBT)
j1 = new_fp("J1", "Screw terminal 2P 5.08 mm  BATTERY", 2.04, -4.0)
pad(j1, 1, -2.54, 0, 1.3, 2.4, "rect", "BAT_IN+"); pad(j1, 2, 2.54, 0, 1.3, 2.4, "circle", "BAT-")
body_box(j1, 10.2, 7.6, 0, 0); shape(j1, pn.SHAPE_T_SEGMENT, pn.F_SilkS, (-4.5, -3.0), (4.5, -3.0))
ref_at(j1, 0, 0, hide=True)

def res(ref, val, x, y, pitch, n1, n2):
    fp = new_fp(ref, val, x, y)
    pad(fp, 1, -pitch / 2, 0, 0.8, 1.6, "circle", n1); pad(fp, 2, pitch / 2, 0, 0.8, 1.6, "circle", n2)
    rect(fp, pn.F_SilkS, pitch - 2.4, 2.4); rect(fp, pn.F_CrtYd, pitch + 2.1, 2.9, width=0.05); ref_at(fp, 0, 0)
    fp.Reference().SetTextSize(pn.VECTOR2I(mm(0.8), mm(0.8)))
    return fp
res("R1", "10k  LDR pull-down", 6.0, 12.5, 7.62, "LDR", "GND")
res("R2", "330R  ring data", 14.5, -12.4, 7.62, "DIN_MCU", "DIN")

# F1 PTC resettable fuse (radial 5.1 mm) in series with the battery +
f1 = new_fp("F1", "PTC resettable fuse 1.85 A hold (RXEF185)", -4.0, 5.5)
pad(f1, 1, -2.55, 0, 0.9, 1.7, "circle", "BAT_IN+"); pad(f1, 2, 2.55, 0, 0.9, 1.7, "circle", "BAT+")
rect(f1, pn.F_SilkS, 9.2, 3.2); rect(f1, pn.F_CrtYd, 9.6, 3.6, width=0.05); ref_at(f1, 0, 2.6)

# D1 1N5822 Schottky across the battery (reverse-polarity crowbar): reversed battery -> D1 conducts -> F1 trips
d1 = new_fp("D1", "1N5822 Schottky 3A (DO-201AD, standing)", 4.6, 3.5)
pad(d1, 1, 0, 0, 1.5, 2.7, "rect", "BAT+"); pad(d1, 2, 5.08, 0, 1.5, 2.7, "circle", "BAT-")     # 1 = cathode (band, body end)
circ(d1, pn.F_SilkS, 2.8); circ(d1, pn.F_CrtYd, 3.0, width=0.05); ref_at(d1, 5.08, 2.4)
shape(d1, pn.SHAPE_T_SEGMENT, pn.F_SilkS, (-2.0, 2.0), (2.0, 2.0), 0.4)

# C1 bulk 470 uF on the 5 V system rail (ring), C2 100 nF ceramic at the ESP 5 V pin
c1 = new_fp("C1", "470uF 16V radial 8 mm", 0.0, -15.5)
pad(c1, 1, -1.75, 0, 0.8, 1.6, "rect", "VSYS"); pad(c1, 2, 1.75, 0, 0.8, 1.6, "circle", "GND")
circ(c1, pn.F_SilkS, 4.1); circ(c1, pn.F_CrtYd, 4.3, width=0.05); text("+", -3.3, -15.5, 0.9); ref_at(c1, 0, 2.3)
c2 = new_fp("C2", "100nF ceramic (104) 2.54 mm", 22.0, -12.4)
pad(c2, 1, -1.27, 0, 0.8, 1.5, "circle", "VSYS"); pad(c2, 2, 1.27, 0, 0.8, 1.5, "circle", "GND")
rect(c2, pn.F_SilkS, 4.2, 2.2); rect(c2, pn.F_CrtYd, 4.6, 2.8, width=0.05); ref_at(c2, 0, -2.1)

# ---- user indicator LED (5 mm, 2-leg) on GPIO7 through R3, legs bent 90 deg into the side window at 145 deg ----
LED_ANG = 145.0
a_ = math.radians(LED_ANG); lx, ly = 30.0 * math.cos(a_), 30.0 * math.sin(a_)
led = new_fp("LED1", "LED 5 mm 2-leg (bend 90 deg into the side window)", lx, ly)
tx_, ty_ = -math.sin(a_), math.cos(a_)
pad(led, 1, -1.27 * tx_, -1.27 * ty_, 0.9, 1.6, "rect", "GND")          # 1 = cathode (K, short leg, flat side)
pad(led, 2, 1.27 * tx_, 1.27 * ty_, 0.9, 1.6, "circle", "LED_A")      # 2 = anode (A, long leg)
circ(led, pn.F_SilkS, 2.9); circ(led, pn.F_CrtYd, 3.2, width=0.05); ref_at(led, -5.0 * math.cos(a_), -5.0 * math.sin(a_))
text("+", lx + 3.0 * tx_ - 1.6 * math.cos(a_), ly + 3.0 * ty_ - 1.6 * math.sin(a_), 0.9)
res("R3", "220R  LED", -14.0, 14.0, 7.62, "LED_A", "LED_MCU")
text("LED IO7", -14.0, 16.3, 0.8)

mh = new_fp("MH", "mechanical", 0, 0); mh.Reference().SetVisible(False); mh.Value().SetVisible(False)
for (x, y) in P["POSTS"]:
    npth(mh, x, y, 4.8); circ(mh, pn.F_CrtYd, 3.9, x, y, 0.05); circ(mh, pn.F_SilkS, 3.9, x, y)
npth(mh, 9.0, -9.5, 0, slot=(5.0, 2.2)); text("LiPo", 9.4, -7.3, 0.8)

# legends
text("BAT  +   -", 2.04, -8.9, 0.8)
text("J2 SW", 28.5, -16.9, 0.8)
for dx, s_ in ((-2.5, "5V"), (0, "DI"), (2.5, "G")): text(s_, dx, -31.9, 0.8)
text("J3 LED RING", -9.6, -28.5, 0.8)
text("J4 LDR", 17.0, 17.4, 0.8)

# ---------- branding ----------
def silk_geom(geom, layer, mirror=False):
    for poly in getattr(geom, "geoms", [geom]):
        if poly.is_empty or poly.area < 1e-4: continue
        poly = orient(poly, 1.0)
        z = pn.PCB_SHAPE(board); z.SetShape(pn.SHAPE_T_POLY); z.SetLayer(layer); z.SetFilled(True); z.SetWidth(0)
        ps = z.GetPolyShape(); ps.NewOutline()
        f = -1 if mirror else 1
        for (px, py) in list(poly.exterior.coords)[:-1]: ps.Append(mm(CX + px), mm(CY - py))
        for hole in poly.interiors:
            ps.NewHole()
            for (px, py) in list(hole.coords)[:-1]: ps.Append(mm(CX + px), mm(CY - py), -1, ps.HoleCount(0) - 1)
        ps.Fracture(pn.SHAPE_POLY_SET.PM_FAST); board.Add(z)

def logotype(height):
    from shapely.ops import unary_union
    geoms, x = [], 0.0
    for s, font in (("Reflect", AW), ("IQ", OB)):
        tp = TextPath((x, 0), s, size=1.0, prop=FontProperties(fname=font)); g = None
        for p in tp.to_polygons():
            if len(p) < 3: continue
            sp = SPoly(p).buffer(0); g = sp if g is None else g.symmetric_difference(sp)
        geoms.append(g); x = g.bounds[2] + 0.12
    allg = unary_union(geoms).buffer(0.03, join_style=2).buffer(-0.03, join_style=2)
    minx, miny, maxx, maxy = allg.bounds; k = height / (maxy - miny)
    allg = affinity.scale(allg, k, k, origin=(minx, miny))
    minx, miny, maxx, maxy = allg.bounds
    return affinity.translate(allg, -(minx + maxx) / 2, -(miny + maxy) / 2)

AW, OB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Fonts", "Audiowide.ttf"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Fonts", "OrbitronBlack.ttf")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logo_poly import logo_geom
BX, BY = -21.0, -14.2
rq = logotype(2.7); W_RQ = rq.bounds[2] - rq.bounds[0]
silk_geom(affinity.translate(rq, BX, BY), pn.F_SilkS)
silk_geom(affinity.translate(logo_geom(13.0), BX + 0.5, BY - 4.6), pn.F_SilkS)
text("SHARD  PCB v3.1", -19.6, BY - 8.6, 0.8)

# bottom side: bigger mirrored branding + version
def mir(g): return affinity.scale(g, -1, 1, origin=(0, 0))
silk_geom(mir(affinity.translate(logotype(3.0), 21.0, -14.0)), pn.B_SilkS)
silk_geom(mir(affinity.translate(logo_geom(14.0), 21.0, -18.6)), pn.B_SilkS)
for s, y, sz in (("SHARD  PCB v3.1", -22.4, 0.8), ("ESP32-S3  2-layer THT", -24.0, 0.8)):
    t = pn.PCB_TEXT(board); t.SetText(s); t.SetLayer(pn.B_SilkS); t.SetTextSize(pn.VECTOR2I(mm(sz), mm(sz)))
    t.SetTextThickness(mm(sz * 0.16)); t.SetPosition(V(-19.6, y)); t.SetMirrored(True); board.Add(t)

board.Save(os.path.join(OUT, "shard_v31.kicad_pcb"))
json.dump({"logo_w": W_RQ, "nets": len(nets), "mod": MOD}, open(os.path.join(OUT, "build.json"), "w"), indent=1)
print("saved; nets", len(nets), "footprints", len(board.GetFootprints()), "ReflectIQ w %.1f" % W_RQ)
