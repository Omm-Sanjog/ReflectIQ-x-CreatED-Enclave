"""CreatED logo -> shapely geometry (mm, y up), width given. Dark + yellow artwork both used (silk is one colour)."""
import re, xml.etree.ElementTree as ET
from svgpathtools import parse_path
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import affinity
LOGO = "/mnt/user-data/uploads/645f864d-CreatED_Logo_Vector.svg"
def logo_geom(width_mm, which="all"):
    root = ET.parse(LOGO).getroot()
    polys = []
    for p in root.iter("{http://www.w3.org/2000/svg}path"):
        fill = p.get("fill", "#000").upper()
        if which == "dark" and not fill.startswith("#2"): continue
        m = re.search(r"translate\(([-\d.]+),([-\d.]+)\)", p.get("transform", ""))
        tx, ty = (float(m.group(1)), float(m.group(2))) if m else (0, 0)
        path = parse_path(p.get("d"))
        for sub in path.continuous_subpaths():
            pts = []
            for seg in sub:
                n = max(4, int(seg.length() / 6))
                pts += [seg.point(t / n) for t in range(n)]
            if len(pts) >= 3:
                pg = Polygon([(z.real + tx, -(z.imag + ty)) for z in pts]).buffer(0)
                polys.append(pg)
    # even-odd style combination per path set
    g = None
    for pg in sorted(polys, key=lambda q: -q.area):
        g = pg if g is None else g.symmetric_difference(pg)
    minx, miny, maxx, maxy = g.bounds
    k = width_mm / (maxx - minx)
    g = affinity.scale(g, k, k, origin=(minx, miny))
    g = affinity.translate(g, -minx - (maxx - minx) * k / 2, -miny - (maxy - miny) * k / 2)
    return g.buffer(0)
if __name__ == "__main__":
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    for w in ("all", "dark"):
        g = logo_geom(16, w); fig, ax = plt.subplots(figsize=(8, 3))
        for q in getattr(g, "geoms", [g]):
            x, y = q.exterior.xy; ax.fill(x, y, "k")
            for h in q.interiors: x, y = h.xy; ax.fill(x, y, "w")
        ax.set_aspect(1); fig.savefig(f"logo_{w}.png", dpi=80); print(w, g.bounds)
