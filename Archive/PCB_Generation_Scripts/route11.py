import os
"""Simple 2-layer grid router (A*, 8-direction, vias) for the SHARD board.
Reads kicad/shard_v7.kicad_pcb, writes kicad/shard_v7_routed.kicad_pcb."""
import math, heapq, json, itertools, sys
import numpy as np
import pcbnew as pn
from PIL import Image, ImageDraw
from shapely.geometry import Point, Polygon, LineString, box as sbox
from shapely import affinity

SRC, DST = "kicad/shard_v31.kicad_pcb", "kicad/shard_v31_routed.kicad_pcb"
P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")))
G = 0.2                          # grid mm
CLR = 0.3                        # copper clearance
EDGE_CLR = 0.6
VIA_D, VIA_DRILL = 0.9, 0.45
POWER = {"GND": 0.8, "VSYS": 1.0, "5V_OUT": 1.0, "BAT_IN+": 1.0, "BAT+": 1.0, "BAT-": 1.0}
SIG_W = 0.35
HALF = 38.0
N = int(2 * HALF / G) + 1
mm = pn.ToMM

b = pn.LoadBoard(SRC)
def w2g(x, y): return int(round((x + HALF) / G)), int(round((HALF - y) / G))    # world -> grid (col,row)
def g2w(c, r): return c * G - HALF, HALF - r * G

# ---- board shape ----

LEDGE_ANG = [52.0, 128.0, 270.0]                  # ring ledges in the body; PCB has matching notches so it slides past
def ledge_notch(a, half=8.0, r0=32.6, r1=40.0):
    from shapely.geometry import Polygon as _P
    import math as _m
    pts = [(r0 * _m.cos(_m.radians(a + half * k / 12)), r0 * _m.sin(_m.radians(a + half * k / 12))) for k in range(-12, 13)]
    pts += [(r1 * _m.cos(_m.radians(a - half * k / 12)), r1 * _m.sin(_m.radians(a - half * k / 12))) for k in range(-12, 13)]
    return _P(pts)
outline = Point(0, 0).buffer(P["PCB_R"], 256).difference(
    affinity.rotate(sbox(-7.5, -42.5, 7.5, -28), P["ROCK_ROT"], origin=(0, 0)))
for _a in LEDGE_ANG: outline = outline.difference(ledge_notch(_a))
inside = outline.buffer(-EDGE_CLR)

# ---- pads ----
pads = []        # (net, shapely geom, (x,y), fp ref)
holes = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        x, y = mm(p.GetPosition().x) - 100, -(mm(p.GetPosition().y) - 100)
        sx, sy = mm(p.GetSize().x), mm(p.GetSize().y)
        if p.GetAttribute() == pn.PAD_ATTRIB_NPTH:
            holes.append((Point(x, y).buffer(max(sx, sy) / 2) if abs(sx - sy) < 0.01 else
                         LineString([(x - (sx - sy) / 2, y), (x + (sx - sy) / 2, y)]).buffer(sy / 2)).buffer(0.3))
            continue
        sh = p.GetShape()
        if sh == pn.PAD_SHAPE_RECT:
            g = sbox(x - sx / 2, y - sy / 2, x + sx / 2, y + sy / 2)
        elif sh == pn.PAD_SHAPE_OVAL and abs(sx - sy) > 0.01:
            if sx > sy: g = LineString([(x - (sx - sy) / 2, y), (x + (sx - sy) / 2, y)]).buffer(sy / 2)
            else: g = LineString([(x, y - (sy - sx) / 2), (x, y + (sy - sx) / 2)]).buffer(sx / 2)
        else:
            g = Point(x, y).buffer(max(sx, sy) / 2)
        net = p.GetNetname()
        pads.append((net, g, (x, y), f"{fp.GetReference()}.{p.GetNumber()}"))

copper = {0: [], 1: []}          # layer -> list of (net, geom)   0=F.Cu 1=B.Cu
for net, g, _, _ in pads:
    copper[0].append((net, g)); copper[1].append((net, g))

def raster(geoms):
    img = Image.new("1", (N, N), 0); d = ImageDraw.Draw(img)
    for g in geoms:
        if g.is_empty: continue
        for poly in getattr(g, "geoms", [g]):
            pts = [w2g(x, y) for x, y in poly.exterior.coords]
            d.polygon(pts, fill=1)
    return np.array(img, dtype=bool)

outside_mask = ~raster([inside])
def blocked_for(net, w):
    m = {}
    for L in (0, 1):
        geoms = [g.buffer(w / 2 + CLR) for n, g in copper[L] if n != net]
        geoms += [h.buffer(w / 2 + CLR) for h in holes]
        m[L] = raster(geoms) | ~raster([inside.buffer(-w / 2)])
    # vias need clearance on both layers
    vg = [g.buffer(VIA_D / 2 + CLR) for L in (0, 1) for n, g in copper[L] if n != net] + [h.buffer(VIA_D / 2 + CLR) for h in holes]
    vg += [pg.buffer(VIA_D / 2 + 0.35) for _, pg, _, _ in pads]          # never drill a via into/next to any pad
    m["via"] = raster(vg) | ~raster([outline.buffer(-EDGE_CLR - VIA_D / 2)])
    return m

DIRS = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
def astar(starts, goal_mask, blk, prefer):
    """starts: list of (c,r,L); goal_mask: dict L->bool array."""
    gc = goal_mask
    goal_pts = np.argwhere(gc[0] | gc[1])
    gx, gy = goal_pts[:, 1].mean(), goal_pts[:, 0].mean()
    def h(c, r): return math.hypot(c - gx, r - gy) * 0.9
    openq = []; best = {}; came = {}
    for s in starts:
        best[s] = 0.0; heapq.heappush(openq, (h(s[0], s[1]), 0.0, s, None))
    while openq:
        f, gcost, cur, prevdir = heapq.heappop(openq)
        if gcost > best.get(cur, 1e18) + 1e-9: continue
        c, r, L = cur
        if gc[L][r, c]:
            path = [cur]
            while cur in came: cur = came[cur]; path.append(cur)
            return path[::-1]
        for dc, dr, cost in DIRS:
            nc, nr = c + dc, r + dr
            if not (0 <= nc < N and 0 <= nr < N) or blk[L][nr, nc]: continue
            step = cost * (1.0 if L == prefer else 1.15)
            if prevdir is not None and prevdir != (dc, dr): step += 0.25
            nxt = (nc, nr, L); ng = gcost + step
            if ng < best.get(nxt, 1e18):
                best[nxt] = ng; came[nxt] = cur; heapq.heappush(openq, (ng + h(nc, nr), ng, nxt, (dc, dr)))
        if not blk["via"][r, c]:
            nxt = (c, r, 1 - L); ng = gcost + 18.0
            if ng < best.get(nxt, 1e18):
                best[nxt] = ng; came[nxt] = cur; heapq.heappush(openq, (ng + h(c, r), ng, nxt, None))
    return None

def cells_of(geom):
    m = raster([geom]); return m

nets = {}
for net, g, xy, ref in pads:
    if net: nets.setdefault(net, []).append((g, xy, ref))
order = ["BAT_IN+", "BAT+", "BAT-", "5V_OUT", "VSYS", "GND", "DIN_MCU", "DIN", "LDR", "+3V3", "LED_MCU", "LED_A"]
def route_all(order):
    global copper
    copper = {0: [(n, g) for n, g, _, _ in pads], 1: [(n, g) for n, g, _, _ in pads]}
    tracks, vias, fails = [], [], []
    for net in order:
        if net not in nets or len(nets[net]) < 2: continue
        w = POWER.get(net, SIG_W)
        plist = nets[net]
        # connect pads one by one to the growing tree (nearest first)
        tree = [plist[0]]; rest = plist[1:]
        tree_geom = {0: [plist[0][0]], 1: [plist[0][0]]}
        while rest:
            # nearest remaining pad to the tree
            rest.sort(key=lambda p: min(Point(p[1]).distance(t[0]) for t in tree))
            tgt = rest.pop(0)
            wt = w
            blk = blocked_for(net, wt)
            # start cells: inside the target pad, both layers; goal: anything in the tree (same net copper)
            sm = cells_of(tgt[0].buffer(-0.05))
            starts = [(int(c), int(r), L) for r, c in np.argwhere(sm) for L in (0, 1)]
            goal = {L: raster([g.buffer(-0.05) for g in tree_geom[L]]) for L in (0, 1)}
            for L in (0, 1): blk[L] = blk[L] & ~goal[L] & ~raster([tgt[0]])
            path = astar(starts[:: max(1, len(starts) // 40)], goal, blk, prefer=0 if net not in POWER else 1)
            if path is None and wt > SIG_W:                       # retry thinner
                wt = SIG_W; blk = blocked_for(net, wt)
                for L in (0, 1): blk[L] = blk[L] & ~goal[L] & ~raster([tgt[0]])
                path = astar(starts[:: max(1, len(starts) // 40)], goal, blk, prefer=0)
            if path is None:
                fails.append((net, tgt[2])); tree.append(tgt); continue
            # convert path to segments per layer + vias
            segs = []; pvias = []
            for (c0, r0, L0), (c1, r1, L1) in zip(path[:-1], path[1:]):
                if L0 != L1:
                    pvias.append(g2w(c0, r0)); continue
                segs.append((L0, g2w(c0, r0), g2w(c1, r1)))
            # merge collinear
            merged = []
            for s in segs:
                if merged and merged[-1][0] == s[0]:
                    L, a, bpt = merged[-1]
                    d1 = (bpt[0] - a[0], bpt[1] - a[1]); d2 = (s[2][0] - s[1][0], s[2][1] - s[1][1])
                    if abs(d1[0] * d2[1] - d1[1] * d2[0]) < 1e-9 and bpt == s[1]:
                        merged[-1] = (L, a, s[2]); continue
                merged.append(s)
            for L, a, bpt in merged:
                tracks.append((net, L, a, bpt, wt))
                ls = LineString([a, bpt]).buffer(wt / 2)
                copper[L].append((net, ls)); tree_geom[L].append(ls)
            for (vx, vy) in pvias:
                vias.append((net, (vx, vy)))
                vg = Point(vx, vy).buffer(VIA_D / 2)
                for L in (0, 1): copper[L].append((net, vg)); tree_geom[L].append(vg)
            tree_geom[0].append(tgt[0]); tree_geom[1].append(tgt[0]); tree.append(tgt)
        pass  # print(f"{net:12s} pads {len(plist)}  segments so far {len(tracks)}  fails {len([f for f in fails if f[0]==net])}", flush=True)

    return tracks, vias, fails

import random
base = order[:]
sig = base[6:]
best = None
for attempt in range(40):
    o = base[:6] + (sig if attempt == 0 else random.Random(attempt).sample(sig, len(sig)))
    tracks, vias, fails = route_all(o)
    print("attempt", attempt, "fails", len(fails), flush=True)
    if best is None or len(fails) < len(best[2]) or (len(fails) == len(best[2]) and len(vias) < len(best[1])):
        best = (tracks, vias, fails)
    if not fails:
        break
tracks, vias, fails = best
# ---- write into the board ----
netinfo = {b.FindNet(n).GetNetname(): b.FindNet(n) for n in nets}
def V(x, y): return pn.VECTOR2I(pn.FromMM(100 + x), pn.FromMM(100 - y))
for net, L, a, bpt, w in tracks:
    t = pn.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*bpt)); t.SetWidth(pn.FromMM(w))
    t.SetLayer(pn.F_Cu if L == 0 else pn.B_Cu); t.SetNet(netinfo[net]); b.Add(t)
for net, (x, y) in vias:
    v = pn.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(pn.FromMM(VIA_D)); v.SetDrill(pn.FromMM(VIA_DRILL))
    v.SetLayerPair(pn.F_Cu, pn.B_Cu); v.SetNet(netinfo[net]); b.Add(v)
b.Save(DST)
json.dump({"tracks": len(tracks), "vias": len(vias), "fails": fails}, open("kicad/route_report.json", "w"), indent=1)
print("tracks", len(tracks), "vias", len(vias), "FAILED:", fails)
