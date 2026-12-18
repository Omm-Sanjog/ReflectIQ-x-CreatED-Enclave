import os
"""
SHARD v7 - original irregular crystal body, balanced top
- body: irregular low-poly hull (random facets, like the first SHARD), slimmer and tapered
- top edge: one even 12-sided rim where the body meets the twist-lock bezel -> clean seam
- short bezel (8 mm) continues that rim; Ø78 opal acrylic with the CreatED logo only
- "ReflectIQ" raised 0.9 mm out of a flat front facet on the body
- side: ESP32 USB-C (+x, berg strips), TP4056 USB-C (-x), LDR + RGB windows, KCD11 rocker (lower right)
"""
import math, os, sys, json
import numpy as np
import trimesh
from manifold3d import Manifold as M, CrossSection as CS
from shapely.geometry import Polygon as SPoly
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import box, cyl, annulus, to_tri, hexrgba

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "final_v74"); os.makedirs(OUT, exist_ok=True)
SEG = 160
RING_OD, RING_ID = 68.0, 54.0
LED_R = (RING_OD + RING_ID) / 4
LIPO = (50.0, 34.0, 10.0)
ACR_D, ACR_T = 78.0, 5.0                         # 5 mm opal white acrylic
FLOOR, Z_LOW = 2.0, 12.5
PCB_R, PCB_Z0, PCB_T = 36.5, 14.5, 1.6
PCB_Z1 = PCB_Z0 + PCB_T
BERG = 8.5
ESP_Z0 = PCB_Z1 + BERG
ESP_USB_Z = ESP_Z0 + 2.6
TP_Z0 = PCB_Z1 + 3.0                            # charge+boost module on a 3 mm spacer
TP_USB_Z = TP_Z0 + 1.6 + 1.12
Z_RING = ESP_Z0 + 1.0 + 3.2 + 0.6                # ring PCB rests on 6 wall ledges, just above the ESP32 USB-C
Z_ACR = 37.3                                     # 4 mm diffusion gap above the LEDs
Z_ACR_TOP = Z_ACR + ACR_T
BEZ_TOP = Z_ACR_TOP + 1.2                        # 41.5 total
Z_SH = 33.5
R_LOW, R_CAV, R_NECK_IN, R_NECK, R_GROOVE = 31.5, 37.0, 36.9, 40.5, 38.9   # neck opened to Ø73.8 so the Ø73 PCB drops in freely
LUG_ANG = [90.0, 210.0, 330.0]
LOCK_TURN = -25.0
CH_Z0, CH_Z1 = Z_SH + 1.0, Z_SH + 3.3
LUG_Z0, LUG_Z1 = Z_SH + 1.2, Z_SH + 3.1
ESP = dict(c=(23.75, 0.0), L=23.5, W=18.0)     # ESP32-S3 Super Mini
TP = dict(c=(-21.5, 0.0), L=28.0, W=17.0)
POSTS = [(8.0, 21.5), (-8.0, 21.5), (8.0, -21.5), (-8.0, -21.5)]
LDR_ANG, RGB_ANG, SIDE_Z = 35.0, 145.0, 19.5
RK = dict(cut=(13.6, 9.1), bezel=(15.8, 10.6), y_panel=-43.0, t=1.5, z=21.0, depth=14.0)
ROCK_ROT = 40.0                                   # rocker sits at -50 deg (lower right)
LABEL_BETA = float(os.environ.get('BETA', 24.0))   # label facet tilt toward the viewer
LAB_CUT = float(os.environ.get('CUT', 5.0))

def arc_band(r_out, r_in, a0, a1, z0, z1, n=24):
    a0, a1 = min(a0, a1), max(a0, a1)
    po = [(r_out * math.cos(math.radians(a0 + (a1 - a0) * i / n)), r_out * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    pi = [(r_in * math.cos(math.radians(a1 - (a1 - a0) * i / n)), r_in * math.sin(math.radians(a1 - (a1 - a0) * i / n))) for i in range(n + 1)]
    return CS([po + pi]).extrude(z1 - z0).translate((0, 0, z0))

# ---------- irregular crystal body, regular top rim ----------
rng = np.random.default_rng(7)                    # same seed family as the original SHARD
def irr_ring(n, rmin, rmax, z, phase):
    pts = []
    for i in range(n):
        a = 2 * math.pi * (i + phase + rng.uniform(-0.2, 0.2)) / n
        r = rng.uniform(rmin, rmax)
        pts.append((r * math.cos(a) * 1.04, r * math.sin(a), z))
    return pts
def reg_ring(r, z, n=12, rot=90.0):
    return [(r * math.cos(math.radians(rot + 360 * i / n)), r * math.sin(math.radians(rot + 360 * i / n)), z) for i in range(n)]
R_SEAM = 44.6
SEAM = reg_ring(R_SEAM, Z_SH)
S_body = M.hull_points(irr_ring(9, 40.5, 44.5, 0.0, 0.0) + irr_ring(9, 47.5, 51.5, 9.0, 0.5)
                       + irr_ring(9, 46.0, 49.0, 21.0, 0.0) + SEAM)
S_bez = M.hull_points([(x, y, Z_SH + 0.3) for x, y, _ in SEAM] + reg_ring(43.6, BEZ_TOP - 1.2) + reg_ring(42.4, BEZ_TOP))

# flat label facet on the front-bottom (-y), tilted toward the viewer
n_lab = np.array([0.0, -math.cos(math.radians(LABEL_BETA)), math.sin(math.radians(LABEL_BETA))])
verts = np.array(S_body.to_mesh().vert_properties)[:, :3]
h_sup = float((verts @ n_lab).max())
D_LAB = h_sup - LAB_CUT
half = M.cube((400, 400, 400), True).translate((0, 0, -200))          # z<=0 half space
x_ax = np.array([1.0, 0, 0]); t_ax = np.cross(n_lab, x_ax); t_ax /= np.linalg.norm(t_ax)
R_lab = np.column_stack([x_ax, t_ax, n_lab])                            # local -> world rotation
def to_world(m_, origin):
    mat = [[R_lab[0, 0], R_lab[0, 1], R_lab[0, 2], origin[0]],
           [R_lab[1, 0], R_lab[1, 1], R_lab[1, 2], origin[1]],
           [R_lab[2, 0], R_lab[2, 1], R_lab[2, 2], origin[2]]]
    return m_.transform(mat)
plane_origin = n_lab * D_LAB
S_cutfull = S_body ^ to_world(half, plane_origin)                       # only to measure the facet
loc_mat = np.column_stack([R_lab.T, -R_lab.T @ plane_origin])
S_loc = S_cutfull.transform(loc_mat.tolist())
sl = S_loc.slice(-0.05)
bxmin, bymin, bxmax, bymax = sl.bounds()
lab_c = ((bxmin + bxmax) / 2, (bymin + bymax) / 2)
FACET_W, FACET_H = bxmax - bxmin, bymax - bymin
# flat recessed plaque (rounded rectangle) - stays clear of the top rim so the seam is untouched
PLQ_W, PLQ_H = min(36.6, FACET_W - 3), 10.0
plq = CS.square((PLQ_W - 6, PLQ_H - 6), True).offset(3.0, CS.square((1, 1)).__class__.__mro__[0] and __import__('manifold3d').JoinType.Round).translate(lab_c)
S_body = S_body - to_world(plq.extrude(30.0), plane_origin)

# ---------- body ----------
body = S_body - cyl(R_LOW, Z_LOW - FLOOR + 0.01, 0, 0, FLOOR, SEG) - cyl(R_CAV, Z_SH + 1 - Z_LOW, 0, 0, Z_LOW, SEG)
neck = annulus(R_NECK, R_NECK_IN, Z_ACR - Z_SH + 0.01, Z_SH - 0.01)
sg = -1
for a in LUG_ANG:
    neck -= arc_band(R_NECK + 1, R_GROOVE, a - 5.5, a + 5.5, CH_Z0, Z_ACR + 1)
    neck -= arc_band(R_NECK + 1, R_GROOVE, a - sg * 5.5, a + LOCK_TURN + sg * 5.5, CH_Z0, CH_Z1)
    neck += arc_band(R_NECK, R_GROOVE - 0.1, a + LOCK_TURN - sg * 9.5, a + LOCK_TURN - sg * 7.5, CH_Z0 - 0.01, CH_Z0 + 0.45)
body += neck
for a in (60, 90, 120, 240, 270, 300):
    body += arc_band(R_CAV + 0.5, 33.0, a - 9, a + 9, Z_LOW - 0.01, PCB_Z0)
for (px, py) in POSTS:
    body += cyl(3.0, PCB_Z0 - FLOOR + 0.01, px, py, FLOOR - 0.01, 40)
    body -= cyl(1.25, 8.0, px, py, PCB_Z0 - 8.0 + 0.01, 24)           # M3 self-tapping pilot, screw head clamps the PCB
LEDGE_ANG = [52.0, 128.0, 270.0]                                      # ring seat: 3 ledges, matched by notches in PCB v2.1
for a in LEDGE_ANG:
    top = arc_band(R_CAV + 0.5, RING_OD / 2 - 1.0, a - 6, a + 6, Z_RING - 0.6, Z_RING)
    root = arc_band(R_CAV + 0.5, R_CAV - 0.2, a - 6, a + 6, Z_RING - 5.0, Z_RING - 4.6)
    body += M.batch_hull([top, root])
    body += arc_band(R_CAV + 0.5, RING_OD / 2 + 0.3, a - 6, a + 6, Z_RING - 0.01, Z_RING + 2.2)
# key-ring hook (+y)
y_hook = 52.5
hook = CS.batch_hull([CS.circle(7.0, 48).translate((0, y_hook)), CS.square((22, 2), True).translate((0, 38.0))]).extrude(7.5)
hook = hook - cyl(3.6, 30, 0, y_hook, -5, 40) - cyl(R_LOW + 0.01, 20, 0, 0, FLOOR, SEG)
body += hook
# ports + windows
for sgn, zc in ((1, ESP_USB_Z), (-1, TP_USB_Z)):
    body -= M.cube((24, 9.6, 3.8), True).translate((sgn * 40, 0, zc))
    body -= M.cube((30, 12.8, 7.2), True).translate((sgn * (R_CAV + 2.0 + 15), 0, zc))
def radial_flared(ang, z, r_in, r_out):
    hole = M.cylinder(40, r_in, r_in, 32).rotate((0, 90, 0)).translate((R_CAV - 3, 0, 0))
    flare = M.cylinder(14, r_in, r_out, 32).rotate((0, 90, 0)).translate((R_CAV + 4, 0, 0))
    return (hole + flare).rotate((0, 0, ang)).translate((0, 0, z))
body -= radial_flared(LDR_ANG, SIDE_Z, 2.7, 4.6)
body -= radial_flared(RGB_ANG, SIDE_Z, 2.6, 4.4)          # 5 mm user LED window (PCB v3.1 LED1)
rock_cuts = (box(RK["cut"][0] + 1.2, -RK["y_panel"] - R_CAV + 2, RK["cut"][1] + 1.2, 0, (RK["y_panel"] - R_CAV + 2) / 2, RK["z"] - (RK["cut"][1] + 1.2) / 2)
             + box(RK["cut"][0], 4, RK["cut"][1], 0, RK["y_panel"] - RK["t"] / 2, RK["z"] - RK["cut"][1] / 2)
             + box(RK["bezel"][0] + 1.0, 30, RK["bezel"][1] + 1.0, 0, RK["y_panel"] - RK["t"] - 15, RK["z"] - (RK["bezel"][1] + 1.0) / 2)).rotate((0, 0, ROCK_ROT))
body -= rock_cuts

# ---------- ReflectIQ raised on the label facet ----------
def text_cs(txt, font, size, x0):
    tp = TextPath((x0, 0), txt, size=size, prop=FontProperties(fname=font))
    geom = None
    for p in tp.to_polygons():
        if len(p) < 3:
            continue
        sp = SPoly(p).buffer(0)
        geom = sp if geom is None else geom.symmetric_difference(sp)      # even-odd
    geom = geom.buffer(0.04, join_style=2).buffer(-0.04, join_style=2)   # remove pinch points (e.g. the Q tail)
    contours = []
    for poly in (getattr(geom, "geoms", None) or [geom]):
        poly = orient(poly, 1.0)
        contours.append(list(poly.exterior.coords)[:-1])
        contours += [list(r.coords)[:-1] for r in poly.interiors]
    return CS(contours), tp.get_extents().width
AW, OB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Fonts", "Audiowide.ttf"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Fonts", "OrbitronBlack.ttf")
TXT_H = 5.2
cs1, w1 = text_cs("Reflect", AW, TXT_H * 1.38, 0)
cs2, w2 = text_cs("IQ", OB, TXT_H * 1.38, 0)
b1 = cs1.bounds(); b2 = cs2.bounds()
gap = 0.7
tw = (b1[2] - b1[0]) + gap + (b2[2] - b2[0])
scale = min(1.0, (PLQ_W - 6) / tw)
cs2 = cs2.translate((b1[2] - b2[0] + gap, 0))
txt = cs1 + cs2
tb = txt.bounds()
txt = txt.translate((-(tb[0] + tb[2]) / 2, -(tb[1] + tb[3]) / 2)).scale((scale, scale)).translate(lab_c)
from manifold3d import JoinType as _JT
txt = txt.offset(0.06, _JT.Miter).offset(-0.06, _JT.Miter).simplify(0.01)   # weld touching contours
emboss = to_world(txt.extrude(0.9 + 0.6).translate((0, 0, -0.6)), plane_origin)
body += emboss
TEXT_SIZE = [round(v * scale, 1) for v in (tb[2] - tb[0], tb[3] - tb[1])]

# ---------- bezel ----------
bezel = S_bez - cyl(R_NECK + 0.3, Z_ACR_TOP - Z_SH, 0, 0, Z_SH, SEG) - cyl(36.0, 30, 0, 0, Z_SH, SEG)
bezel -= cyl(ACR_D / 2 + 0.3, Z_ACR_TOP - Z_ACR + 0.01, 0, 0, Z_ACR, SEG)
for a in LUG_ANG:
    bezel += arc_band(R_NECK + 0.31, R_GROOVE + 0.25, a + LOCK_TURN - 4, a + LOCK_TURN + 4, LUG_Z0, LUG_Z1)
bezel += box(4.0, 2.0, ACR_T, 0, ACR_D / 2 - 0.6, Z_ACR) ^ cyl(ACR_D / 2 + 0.4, ACR_T, 0, 0, Z_ACR, SEG)
acrylic = cyl(ACR_D / 2, ACR_T, 0, 0, Z_ACR, SEG) - box(4.4, 2.4, ACR_T + 2, 0, ACR_D / 2 - 0.6, Z_ACR - 1)

# ---------- components ----------
def pcb_solid():
    p = cyl(PCB_R, PCB_T, 0, 0, PCB_Z0, SEG)
    p -= box(15, 14.5, 5, 0, -35.25, PCB_Z0 - 1).rotate((0, 0, ROCK_ROT))
    for (px, py) in POSTS:
        p -= cyl(2.4, 5, px, py, PCB_Z0 - 1, 24)
    for a in LEDGE_ANG:                                   # PCB v2.1 notches (r >= 32.6, +-8 deg)
        p -= arc_band(45.0, 32.6, a - 8, a + 8, PCB_Z0 - 1, PCB_Z0 + 5)
    return p
C = {"pcb": pcb_solid(), "lipo": box(*LIPO, 0, 0, FLOOR)}
ex, ey = ESP["c"]
C["esp"] = box(ESP["L"], ESP["W"], 1.0, ex, ey, ESP_Z0) + box(7.4, 9.0, 3.2, ex + ESP["L"] / 2 - 3.4, ey, ESP_Z0 + 1.0) + box(5, 5, 0.9, ex - 2, ey, ESP_Z0 + 1.0)
C["berg"] = box(22.9, 2.54, BERG, ex, ey + 7.62, PCB_Z1) + box(22.9, 2.54, BERG, ex, ey - 7.62, PCB_Z1)
tx, ty = TP["c"]
C["tp4056"] = box(25.2, 20.0, 1.6, -21.96, 0.15, TP_Z0) + box(7.4, 9.0, 3.2, -35.5 + 3.7 + 0.94, 0.0, TP_USB_Z - 1.6) + box(25.2, 20.0, 3.0, -21.96, 0.15, PCB_Z1)
C["ring_pcb"] = annulus(RING_OD / 2, RING_ID / 2, 1.6, Z_RING)
leds = M()
for i in range(16):
    a = 2 * math.pi * i / 16 + math.pi / 16
    leds += M.cube((5, 5, 1.6), True).rotate((0, 0, math.degrees(a))).translate((LED_R * math.cos(a), LED_R * math.sin(a), Z_RING + 2.4))
C["leds"] = leds
C["rocker"] = (box(RK["bezel"][0], 2.5, RK["bezel"][1], 0, RK["y_panel"] - RK["t"] - 1.25, RK["z"] - RK["bezel"][1] / 2)
               + box(RK["cut"][0] - 0.3, RK["depth"], RK["cut"][1] - 0.3, 0, RK["y_panel"] + RK["depth"] / 2 - 0.01, RK["z"] - (RK["cut"][1] - 0.3) / 2)).rotate((0, 0, ROCK_ROT))
def side_part(ang, r_head):
    a = math.radians(ang)
    head = M.cylinder(5.0, r_head, r_head, 24).rotate((0, 90, 0)).translate((R_CAV - 3.0, 0, 0)).rotate((0, 0, ang)).translate((0, 0, SIDE_Z))
    legs = box(1.0, 3.0, SIDE_Z - PCB_Z1, (R_CAV - 4.0) * math.cos(a), (R_CAV - 4.0) * math.sin(a), PCB_Z1)
    return head + legs
C["ldr"] = side_part(LDR_ANG, 2.55)
C["led"] = side_part(RGB_ANG, 2.5)
C["jst"] = box(9.9, 5.8, 9.5, 0.0, -27.9, PCB_Z1) + box(7.4, 5.8, 9.5, 28.5, -13.0, PCB_Z1) + box(7.4, 5.8, 9.5, 17.0, 13.5, PCB_Z1)
C["screw_term"] = box(10.2, 7.6, 10.0, 2.04, -4.0, PCB_Z1)
C["fuse_diode"] = box(9.2, 3.2, 13.0, -4.0, 5.5, PCB_Z1) + cyl(2.7, 9.5, 4.6, 3.5, PCB_Z1 + 0.5, 24)
C["cap"] = cyl(4.0, 12.0, 0.0, -15.5, PCB_Z1, 24)
C["resistors"] = sum((M.cylinder(6.3, 1.25, 1.25, 16).rotate((0, 90, 0)).translate((x - 3.15, y, PCB_Z1 + 1.3)) for x, y in ((6.0, 12.5), (14.5, -12.4), (-14.0, 14.0))), M())
C["screws"] = sum((cyl(1.25, 8.0, px, py, PCB_Z1 - 8.0) + cyl(2.75, 2.0, px, py, PCB_Z1) for px, py in POSTS), M())

# ---------- checks ----------
printed = {"body": body, "bezel": bezel, "acrylic": acrylic}
rep = {}
for k, v in C.items():
    for pn_, pm in printed.items():
        if k == "screws" and pn_ == "body":
            continue
        vol = (v ^ pm).volume()
        if vol > 0.3:
            rep[f"{k} x {pn_}"] = round(vol, 2)
for a_, b_ in (("acrylic", "bezel"), ("acrylic", "body")):
    vol = (printed[a_] ^ printed[b_]).volume()
    if vol > 0.3:
        rep[f"{a_} x {b_}"] = round(vol, 2)
ok_pairs = [{"pcb", "led"}, {"pcb", "ldr"}, {"pcb", "screws"}, {"esp", "berg"}, {"ring_pcb", "leds"}, {"pcb", "berg"}, {"pcb", "tp4056"}, {"pcb", "ldr"}, {"pcb", "rgb_led"}]
inter = {}
names = list(C)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        if {names[i], names[j]} in ok_pairs:
            continue
        v = (C[names[i]] ^ C[names[j]]).volume()
        if v > 0.3:
            inter[f"{names[i]} x {names[j]}"] = round(v, 2)
gb = (S_body + S_bez).bounding_box()
seam_b = (S_body ^ box(500, 500, 0.2, 0, 0, Z_SH - 0.2)).volume() / 0.2
seam_z = (S_bez ^ box(500, 500, 0.2, 0, 0, Z_SH + 0.3)).volume() / 0.2
unl = bezel.rotate((0, 0, -LOCK_TURN))
drop = max(round((unl.translate((0, 0, dz)) ^ body).volume(), 3) for dz in (0, 1, 2, 4, 8, 20))
probe = (cyl(R_CAV + 2.0, Z_SH - Z_LOW - 1, 0, 0, Z_LOW + 0.5, SEG) - cyl(R_CAV + 0.05, 99, 0, 0, 0, SEG)) + \
        (cyl(R_LOW + 2.0, Z_LOW - FLOOR - 0.5, 0, 0, FLOOR + 0.2, SEG) - cyl(R_LOW + 0.05, 99, 0, 0, 0, SEG))
cuts = M()
for sgn, zc in ((1, ESP_USB_Z), (-1, TP_USB_Z)):
    cuts += M.cube((24, 9.6, 3.8), True).translate((sgn * 40, 0, zc)) + M.cube((30, 12.8, 7.2), True).translate((sgn * (R_CAV + 2.0 + 15), 0, zc))
cuts += radial_flared(LDR_ANG, SIDE_Z, 2.7, 4.6) + radial_flared(RGB_ANG, SIDE_Z, 2.6, 4.4) + rock_cuts
tot = (body + bezel).bounding_box()
print("gem", [round(gb[i + 3] - gb[i], 1) for i in range(3)], " with hook", [round(tot[i + 3] - tot[i], 1) for i in range(3)],
      " H/D", round(BEZ_TOP / (gb[3] - gb[0]), 2))
print("label facet", round(FACET_W, 1), "x", round(FACET_H, 1), "mm  text", TEXT_SIZE, "mm")
print("collisions vs printed", rep or "none")
print("parts vs parts", inter or "none")
print("pieces", [len(x.decompose()) for x in (body, bezel, acrylic)])
print("ring Z", Z_RING, "LED top", Z_RING + 3.2, "acrylic", Z_ACR, "gap", round(Z_ACR - Z_RING - 3.2, 1), "H", BEZ_TOP)
print(f"seam body {seam_b:.0f} vs bezel {seam_z:.0f} mm2;  bayonet drop {drop}")
print("unexplained thin-wall gaps", round(((probe - body) - cuts).volume(), 2))

scene = trimesh.Scene()
COL = {"body": "#f5c400", "bezel": "#f5c400", "frame": "#f4f4f0"}
for n, m_ in (("body", body), ("bezel", bezel)):
    tm = to_tri(m_); tm.export(os.path.join(OUT, f"{n}.stl"))
    t2 = tm.copy(); t2.visual.face_colors = hexrgba(COL[n]); scene.add_geometry(t2, node_name=n, geom_name=n)
CC = {"pcb": "#1c6b38", "lipo": "#b8bcc4", "esp": "#2a2d33", "berg": "#111111", "tp4056": "#2453a8", "ring_pcb": "#1a1a1a",
      "leds": "#fff4dc", "rocker": "#141414", "ldr": "#e06030", "jst": "#f2f2f2", "cap": "#2f5fc8",
      "resistors": "#d8b98c", "screws": "#9aa0a8", "led": "#ff3b30", "screw_term": "#2c7a3a", "fuse_diode": "#e0a020"}
for k, m_ in C.items():
    tm = to_tri(m_); tm.visual.face_colors = hexrgba(CC[k])
    scene.add_geometry(tm, node_name="c_" + k, geom_name="c_" + k)
scene.export(os.path.join(OUT, "shard74.glb"))
to_tri(acrylic).export(os.path.join(OUT, "acrylic.stl"))
