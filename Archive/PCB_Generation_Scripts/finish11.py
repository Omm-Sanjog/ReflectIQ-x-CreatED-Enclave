import os
import pcbnew as pn, json
from shapely.geometry import Point, box as sbox
from shapely import affinity
P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")))
b = pn.LoadBoard("kicad/shard_v31_routed.kicad_pcb")
gnd = b.FindNet("GND")
outline = Point(0, 0).buffer(P["PCB_R"] - 0.5, 128).difference(affinity.rotate(sbox(-8.0, -43, 8.0, -27.5), P["ROCK_ROT"], origin=(0, 0)))
for layer in (pn.F_Cu, pn.B_Cu):
    z = pn.ZONE(b); z.SetLayer(layer); z.SetNet(gnd)
    z.SetLocalClearance(pn.FromMM(0.35)); z.SetMinThickness(pn.FromMM(0.25))
    z.SetPadConnection(pn.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(pn.FromMM(0.4)); z.SetThermalReliefSpokeWidth(pn.FromMM(0.5))
    z.SetIslandRemovalMode(pn.ISLAND_REMOVAL_MODE_ALWAYS)
    ol = z.Outline(); ol.NewOutline()
    for x, y in list(outline.exterior.coords)[:-1]:
        ol.Append(pn.FromMM(100 + x), pn.FromMM(100 - y))
    b.Add(z)
pn.ZONE_FILLER(b).Fill(b.Zones())
b.BuildConnectivity()
print("unconnected items:", b.GetConnectivity().GetUnconnectedCount(False))
b.Save("kicad/shard_v31_routed.kicad_pcb")
ok = pn.WriteDRCReport(b, "kicad/drc_report.txt", pn.EDA_UNITS_MILLIMETRES, True)
print("drc written:", ok)
