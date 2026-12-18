"""
Pedestrian beacon - 5 enclosure concepts.
Parametric: change the component dimensions at the top and re-run.
Units: mm. Z = depth (0 = back face), ring faces +Z. Y up, X right.
"""
import math, json, os
import numpy as np
import manifold3d as m
import trimesh
from manifold3d import Manifold as M, CrossSection as CS, JoinType

OUT = os.path.join(os.path.dirname(__file__), "out")
os.makedirs(OUT, exist_ok=True)
SEG = 128

# ---------------- component dimensions (MEASURE YOURS) ----------------
RING_OD, RING_ID, RING_T = 86.0, 72.0, 3.5      # CJMCU-style 24-bit WS2812 ring
BATT_HOLDER = (77.0, 21.0, 19.0)                # single 18650 holder L x W x H
ESP = (18.0, 22.5, 12.0)                        # ESP32-C3 Super Mini on female headers
TP = (17.0, 28.0, 5.0)                          # TP4056 Type-C (with protection)
LDR = (32.0, 14.0, 6.5)                         # LDR module incl. LDR head
# -----------------------------------------------------------------------

FLOOR = 2.4          # back wall
H = 29.0             # body top (split line)
PLATE = 2.4          # lid face thickness
HTOT = H + PLATE
WALL = 2.2
CLR = 0.3            # print clearance

R_RING_O, R_RING_I = RING_OD / 2, RING_ID / 2
Z_RING_TOP = H - 1.0                # diffuser flange sits H-1..H
Z_RING_BOT = Z_RING_TOP - RING_T

# internal layout (x, y centres)
BATT_C = (0.0, 5.0)
ESP_C = (0.0, 28.5)
TP_C = (0.0, -30.5)
TP_Z0 = FLOOR + 4.0                 # on 4 mm standoffs
LDR_CS = [(-16.5, 0.0), (16.5, 0.0)]
EYE_X = 29.5                        # LDR head position (outer end of module)
POST_ANG = [60, 120, 240, 300]
POST_R = (R_RING_O + R_RING_I) / 2
LED_POS = (0.0, -21.0)              # 5 mm status RGB LED in the face
USB_Z = TP_Z0 + 1.6 + 1.6           # centre of USB-C receptacle
SW_POS = (-1, -17.0)                # switch on left wall (x sign)


def box(sx, sy, sz, cx=0, cy=0, z0=0):
    return M.cube((sx, sy, sz), True).translate((cx, cy, z0 + sz / 2))


def cyl(r, h, cx=0, cy=0, z0=0, n=SEG):
    return M.cylinder(h, r, r, n).translate((cx, cy, z0))


def annulus(ro, ri, h, z0=0):
    return cyl(ro, h, z0=z0) - cyl(ri, h + 2, z0=z0 - 1)


def rounded(cs, r):
    return cs.offset(-r, JoinType.Round).offset(r, JoinType.Round) if r > 0 else cs


def slice_stack(outline, prof, z0, z1, n=40):
    """Convex solid: hull of thin slices, inset prof(z) at height z."""
    sl = []
    for i in range(n + 1):
        z = z0 + (z1 - z0) * i / n
        d = prof(z)
        s = outline.offset(-d, JoinType.Round) if d > 1e-4 else outline
        sl.append(s.extrude(0.01).translate((0, 0, z)))
    return M.batch_hull(sl)


def fillet_profile(rb, rf, top=HTOT, chamfer=False):
    def p(z):
        d = 0.0
        if rb > 0 and z < rb:
            d = max(d, rb - math.sqrt(max(rb * rb - (rb - z) ** 2, 0)))
        if rf > 0 and z > top - rf:
            t = z - (top - rf)
            d = max(d, t if chamfer else rf - math.sqrt(max(rf * rf - t * t, 0)))
        return d
    return p


# ---------------- shared internals ----------------
def components():
    parts = {}
    bx, by = BATT_C
    hold = box(BATT_HOLDER[0], BATT_HOLDER[1], BATT_HOLDER[2], bx, by, FLOOR)
    cell = M.cylinder(65, 9.25, 9.25, 48).rotate((0, 90, 0)).translate((bx - 32.5, by, FLOOR + 10.5))
    parts["battery_18650"] = hold - box(70, 19, 20, bx, by, FLOOR + 2) + cell
    parts["esp32_c3"] = box(*ESP, *ESP_C, FLOOR)
    parts["tp4056"] = box(*TP, *TP_C, TP_Z0) + box(9, 3.5, 3.2, TP_C[0], TP_C[1] - TP[1] / 2 + 1.2, TP_Z0 + 1.6)
    ring = annulus(R_RING_O, R_RING_I, 1.6, Z_RING_BOT)
    for i in range(24):
        a = 2 * math.pi * i / 24
        ring += M.cube((5, 5, 1.6), True).rotate((0, 0, math.degrees(a))).translate(
            (POST_R * math.cos(a), POST_R * math.sin(a), Z_RING_BOT + 1.6 + 0.8))
    parts["ws2812_ring"] = ring
    ldr = M()
    for (cx, cy) in LDR_CS:
        ldr += box(LDR[0], LDR[1], 1.6, cx, cy, H - LDR[2])
        ex = EYE_X * (1 if cx > 0 else -1)
        ldr += cyl(2.6, LDR[2] - 1.6, ex, cy, H - LDR[2] + 1.6, 24)
    parts["ldr_modules"] = ldr
    parts["status_led"] = cyl(2.5, 8.5, *LED_POS, H - 8.5, 24)
    return parts


def body_and_lid(outline, prof, extra_body=None, cut_body=None, extra_lid=None, cut_lid=None,
                 usb_dir=(0, -1), sw_side=-1):
    S = slice_stack(outline, prof, 0, HTOT)
    inner_prof = lambda z: prof(z) + WALL
    cav = slice_stack(outline, inner_prof, FLOOR, HTOT + 0.5)
    cav = cav ^ box(400, 400, HTOT, 0, 0, FLOOR)
    top_sl = outline.offset(-inner_prof(H), JoinType.Round)       # narrowest opening
    # body
    body = (S ^ box(400, 400, H, 0, 0, 0)) - cav
    body -= top_sl.offset(0.45, JoinType.Round).extrude(1.0).translate((0, 0, H - 3.5))  # snap groove
    for a in POST_ANG:                                            # ring support posts
        ar = math.radians(a)
        body += cyl(2.2, Z_RING_BOT - FLOOR - 0.1, POST_R * math.cos(ar), POST_R * math.sin(ar), FLOOR - 0.01, 32)
    # TP4056 standoff cradle + ESP cradle rails
    body += box(TP[0] + 3.2, 2, 4.0, TP_C[0], TP_C[1] + TP[1] / 2 - 4, FLOOR - 0.01)
    body += box(TP[0] + 3.2, 2, 4.0, TP_C[0], TP_C[1] - TP[1] / 2 + 6, FLOOR - 0.01)
    for sx in (-1, 1):
        body += box(1.6, 22, 6, sx * (BATT_HOLDER[0] / 2 + 1.0), BATT_C[1], FLOOR - 0.01)  # battery end stops
    # USB-C port (pointing -y)
    usb = M.cube((12.5, 40, 7.0), True).translate((TP_C[0], TP_C[1] - TP[1] / 2 - 20, USB_Z))
    body -= usb
    # slide switch slot on side wall
    sw = box(40, 9.5, 5.0, sw_side * 60, SW_POS[1], 9.0)
    body -= sw
    if extra_body is not None:
        body += extra_body
    if cut_body is not None:
        body -= cut_body
    # lid
    lid = S ^ box(400, 400, PLATE + 5, 0, 0, H)
    skirt_o = top_sl.offset(-CLR, JoinType.Round)
    skirt = skirt_o.extrude(5.0).translate((0, 0, H - 5.0)) - skirt_o.offset(-1.6, JoinType.Round).extrude(7).translate((0, 0, H - 6))
    bumps = skirt_o.offset(0.4, JoinType.Round).extrude(0.8).translate((0, 0, H - 3.4))
    bumps = (bumps - skirt_o.extrude(10).translate((0, 0, H - 8)))
    wedges = M()
    for a in (0, 90, 180, 270):
        wedges += M.cube((200, 14, 2), True).translate((100, 0, H - 3)).rotate((0, 0, a + 45))
    lid += skirt + (bumps ^ wedges)
    lid += annulus(35.0, 33.8, 5.0, H - 5.0)                       # inner light baffle
    lid -= annulus(43.2, 35.8, 20, H - 5)                          # diffuser window
    lid -= annulus(44.0 + CLR, 35.1 - CLR, 1.0, H - 1.0)
    SPK = [97.5, 217.5, 337.5]     # three 1.6 mm bridges, set between LEDs
    for a in SPK:
        lid += (M.cube((10.6, 1.6, PLATE + 6), True).translate((39.5, 0, H + (PLATE + 6) / 2)).rotate((0, 0, a))) ^ S ^ box(500, 500, PLATE + 6, 0, 0, H)           # diffuser flange recess
    for sx in (-1, 1):                                             # LDR eyes
        lid -= cyl(2.9, 20, sx * EYE_X, LDR_CS[0][1], H - 2, 32)
    lid -= cyl(2.6, 20, *LED_POS, H - 2, 32)                       # status LED
    if extra_lid is not None:
        lid += extra_lid
    if cut_lid is not None:
        lid -= cut_lid
    # diffuser (translucent)
    dtop = HTOT + 1.0
    diff = annulus(44.0, 35.1, 1.0, H - 1.0) + annulus(43.0, 36.0, dtop - H, H)
    # soft dome on diffuser front
    dome = M.revolve(CS([[(36.0, 0), (43.0, 0), (43.0, 0.2), (42.0, 0.9), (39.5, 1.2), (37.0, 0.9), (36.0, 0.2)]]), SEG)
    diff += dome.translate((0, 0, dtop - 0.01))
    for a in SPK:
        diff -= M.cube((12, 2.2, 10), True).translate((39.5, 0, H + 5)).rotate((0, 0, a))
    return body, lid, diff, S


# ---------------- outlines ----------------
def circle(r):
    return CS.circle(r, SEG)


def poly(pts):
    return CS([pts])


def regular(n, R, rot=0):
    return poly([(R * math.cos(math.radians(rot + 360 * i / n)), R * math.sin(math.radians(rot + 360 * i / n))) for i in range(n)])


def ellipse(a, b, n=SEG):
    return poly([(a * math.cos(2 * math.pi * i / n), b * math.sin(2 * math.pi * i / n)) for i in range(n)])


def strap_lug(cy_sign, width=34, reach=11, slot=(26, 4.0), z=5.0, base_r=50):
    """flat lug on top/bottom with strap slot, printed on bed."""
    cy = cy_sign * (base_r + reach / 2 - 3)
    lug = rounded(CS.square((width, reach + 6), True), 3).extrude(z).translate((0, cy, 0))
    slot_cy = cy_sign * (base_r + reach - 5.5)
    lug -= rounded(CS.square(slot, True), 1.5).extrude(z + 2).translate((0, slot_cy, -1))
    return lug


CONCEPTS = []


def concept(fn):
    CONCEPTS.append(fn)
    return fn


@concept
def halo():
    """Minimal / Scandi: smooth round puck, soft edges, flush strap lugs."""
    R = 50.5
    ol = circle(R)
    prof = fillet_profile(4.0, 3.5)
    lugs = strap_lug(1, base_r=R) + strap_lug(-1, base_r=R)
    # subtle radial groove on face around diffuser
    groove = annulus(46.5, 45.7, 1.0, HTOT - 0.6)
    b, l, d, S = body_and_lid(ol, prof, extra_body=lugs, cut_lid=groove)
    return dict(id="halo", name="HALO", genre="Minimal / Scandi", body=b, lid=l, diffuser=d,
                blurb="Clean round puck with soft 4 mm edges and a thin engraved halo line around the light ring. "
                      "Two flush strap lugs thread onto a backpack or bag strap.",
                colors=dict(body="#ECEAE4", lid="#ECEAE4", diffuser="#FFFFFF"))


@concept
def hexcore():
    """Industrial / brutalist: hex body, real M3 corner screws, ribbed flanks, carabiner loop."""
    Rc = 60.0
    ol = rounded(regular(6, Rc, 30), 4.0)
    prof = fillet_profile(1.2, 1.2, chamfer=True)
    corners = [(Rc * 0.86 * math.cos(math.radians(30 + 60 * i)), Rc * 0.86 * math.sin(math.radians(30 + 60 * i))) for i in range(6)]
    # bosses in corners (solid) and holes
    boss = M()
    holes_b, holes_l, heads = M(), M(), M()
    for (x, y) in corners:
        boss += cyl(4.6, H - FLOOR, x, y, FLOOR - 0.01, 40)
        holes_b += cyl(1.25, H - 4, x, y, 6, 24)          # M3 self-tap pilot
        holes_l += cyl(1.7, 20, x, y, H - 1, 24)          # clearance
        holes_l += cyl(3.1, 2, x, y, HTOT - 1.3, 40)      # counterbore for head
    # ribs on flanks (horizontal grooves around side)
    ribs = M()
    for k in range(4):
        z = 7 + k * 5
        ribs += (slice_stack(ol, lambda zz: 0, z, z + 1.6, 2) - slice_stack(ol, lambda zz: 0.8, z - 1, z + 3, 2))
    # carabiner loop at top-left corner
    cx, cy = corners[2]
    loop = (cyl(9.0, 8, cx * 1.12, cy * 1.12, 0, 48) - cyl(5.0, 20, cx * 1.16, cy * 1.16, -1, 40))
    b, l, d, S = body_and_lid(ol, prof, extra_body=boss + loop, cut_body=holes_b + ribs, cut_lid=holes_l)
    return dict(id="hexcore", name="HEX-CORE", genre="Industrial / Brutalist", body=b, lid=l, diffuser=d,
                blurb="Hexagonal body with chamfered edges, six real M3 screws holding the face on, grip ribs on the flanks "
                      "and a heavy carabiner loop on one corner.",
                colors=dict(body="#3A3D42", lid="#F2B807", diffuser="#FFFFFF"))


@concept
def pebble():
    """Organic / biomorphic: soft oval pebble, big fillets, lanyard ear."""
    ol = ellipse(57.0, 54.0)
    prof = fillet_profile(9.0, 9.0)
    ear = (cyl(10, 9, 0, 56.5, 0, 48) - cyl(4.5, 30, 0, 59.5, -1, 40))
    ear = ear ^ slice_stack(circle(14), fillet_profile(3, 3, top=9), 0, 9).translate((0, 56.5, 0))
    b, l, d, S = body_and_lid(ol, prof, extra_body=ear)
    return dict(id="pebble", name="PEBBLE", genre="Organic / Biomorphic", body=b, lid=l, diffuser=d,
                blurb="A smooth river-stone shape with very soft 9 mm edges and no hard lines. It feels good in the hand "
                      "and has a lanyard ear at the top for a zip, keychain or bag loop.",
                colors=dict(body="#7FB3A3", lid="#7FB3A3", diffuser="#FFFFFF"))


@concept
def visor():
    """Sci-fi / techwear: faceted shield, chamfers, wing cuts, rear strap slots."""
    pts = [(-58, 30), (-50, -22), (0, -62), (50, -22), (58, 30), (40, 50), (-40, 50)]  # CCW
    ol = rounded(poly(pts), 3.0)
    prof = fillet_profile(2.5, 4.5, chamfer=True)
    # wing accent cuts (shallow V grooves on face)
    accents = M()
    for sx in (-1, 1):
        g = poly([(sx * 47, 34), (sx * 53, 30), (sx * 47, -12), (sx * 44, -10)][::(1 if sx < 0 else -1)])
        accents += g.extrude(2).translate((0, 0, HTOT - 0.8))
    chev = poly([(-6, -50), (0, -55), (6, -50), (6, -47), (0, -52), (-6, -47)]).extrude(2).translate((0, 0, HTOT - 0.8))
    # rear strap bars: two slots through raised back rails
    rails = M()
    cut = M()
    for sx in (-1, 1):
        rails += box(10, 70, 4.0, sx * 30, 2, -3.99)
        cut += box(12, 40, 3.0, sx * 30, 2, -4.5)
    b, l, d, S = body_and_lid(ol, prof, extra_body=rails, cut_body=cut, cut_lid=accents + chev)
    return dict(id="visor", name="VISOR", genre="Sci-fi / Techwear", body=b, lid=l, diffuser=d,
                blurb="Shield-shaped body with sharp chamfered edges, engraved wing lines and a chevron on the face. "
                      "Two strap tunnels on the back let a strap slide straight through behind it.",
                colors=dict(body="#15171C", lid="#15171C", diffuser="#FFFFFF"))


@concept
def lens():
    """Retro camera-lens: stepped bezel, knurled grip band, side strap lugs."""
    R = 50.5
    ol = circle(R)
    prof = fillet_profile(2.0, 0.8, chamfer=True)
    # knurl band on the body side
    kn = M()
    for i in range(72):
        kn += M.cube((1.6, 4, 12), True).translate((R + 0.7, 0, 15)).rotate((0, 0, i * 5))
    # stepped bezel on the lid face
    bezel = annulus(R - 1.5, 44.6, 1.6, HTOT - 0.01) + annulus(R - 4.5, 44.6, 2.6, HTOT - 0.01)
    # side lugs like a camera strap lug
    lugs = M()
    for sx in (-1, 1):
        lug = rounded(CS.square((14, 26), True), 3).extrude(10).translate((sx * (R + 4), 0, 6))
        lug -= cyl(3.0, 30, 0, 0, -15).rotate((90, 0, 0)).translate((sx * (R + 6), 0, 11))
        lugs += lug
    b, l, d, S = body_and_lid(ol, prof, extra_body=lugs, cut_body=kn, extra_lid=bezel)
    # bezel adds height: raise diffuser so it sits flush with top step
    return dict(id="lens", name="LENS", genre="Retro camera-lens", body=b, lid=l, diffuser=d.translate((0, 0, 0)),
                blurb="Looks like a vintage camera lens: a knurled grip band, a stepped bezel around the light, "
                      "and side strap lugs for a camera-style sling or bag strap.",
                colors=dict(body="#1E1E1E", lid="#B8BCC2", diffuser="#FFFFFF"))


# ---------------- export ----------------
def to_tri(man):
    mesh = man.to_mesh()
    v = np.array(mesh.vert_properties)[:, :3]
    f = np.array(mesh.tri_verts)
    return trimesh.Trimesh(v, f, process=True)


COMP_COLORS = {"battery_18650": "#2F6FDE", "esp32_c3": "#1E8A4C", "tp4056": "#2E5FA8",
               "ws2812_ring": "#202020", "ldr_modules": "#B23A3A", "status_led": "#F5F5F5"}


def hexrgba(h, a=255):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)] + [a]


def main():
    comps = components()
    report = []
    meta = []
    for fn in CONCEPTS:
        c = fn()
        cid = c["id"]
        scene = trimesh.Scene()
        stats = {}
        for part in ("body", "lid", "diffuser"):
            tm = to_tri(c[part])
            tm.export(os.path.join(OUT, f"{cid}_{part}.stl"))
            t2 = tm.copy()
            t2.visual.face_colors = hexrgba(c["colors"][part], 255)
            scene.add_geometry(t2, node_name=part, geom_name=f"{cid}_{part}")
            stats[part] = dict(watertight=bool(tm.is_watertight), vol_cm3=round(tm.volume / 1000, 1))
        for k, man in comps.items():
            tm = to_tri(man)
            tm.visual.face_colors = hexrgba(COMP_COLORS[k])
            scene.add_geometry(tm, node_name="comp_" + k, geom_name=f"{cid}_comp_{k}")
        scene.export(os.path.join(OUT, f"{cid}.glb"))
        # collision check: components vs printed parts
        clashes = {}
        printed = c["body"] + c["lid"] + c["diffuser"]
        for k, man in comps.items():
            v = (man ^ printed).volume()
            if v > 0.5:
                clashes[k] = round(v, 1)
        bb = (c["body"] + c["lid"] + c["diffuser"]).bounding_box()
        size = [round(bb[i + 3] - bb[i], 1) for i in range(3)]
        report.append(dict(id=cid, size_mm=size, clashes=clashes, parts=stats))
        meta.append(dict(id=cid, name=c["name"], genre=c["genre"], blurb=c["blurb"], size=size,
                         colors=c["colors"]))
        print(cid, size, clashes, stats)
    json.dump(meta, open(os.path.join(OUT, "concepts.json"), "w"), indent=1)
    json.dump(report, open(os.path.join(OUT, "report.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
