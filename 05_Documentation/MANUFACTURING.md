# Manufacturing

## PCB

Upload [`01_Production_Files/PCB/SHARD_v3.1_Gerbers_for_JLCPCB.zip`](../01_Production_Files/PCB) to JLCPCB, PCBWay or any fab.

| Option | Value |
|---|---|
| Layers | 2 |
| Thickness | 1.6 mm |
| Size | 73 × 73 mm (round outline) |
| Min track / spacing | Standard (≥ 0.3 mm used) |
| Surface finish | HASL is fine; lead-free HASL for classrooms |
| Colour | Any |

Before ordering, measure the row spacing of your ESP32-S3 Super Mini boards (footprint assumes 15.24 mm).

## 3D-printed parts

Files: [`01_Production_Files/3D_Print`](../01_Production_Files/3D_Print)

| Part | File | Qty |
|---|---|:---:|
| Body | `SHARD_Body_v7.4.stl` | 1 |
| Bezel (twist-lock) | `SHARD_Bezel_v7.stl` | 1 |
| Charge-module spacer | `SHARD_Module_Spacer_3mm.stl` | 1 |

Each part prints as a single piece. Suggested starting settings (tune for your printer): PLA+ or PETG, 0.2 mm layers, 3–4 walls, 20–25 % infill. Check the side windows and strap slot in your slicer for overhangs and add supports only where it asks for them.
Reference colours: orange body, black bezel.

## Acrylic top

Files: [`01_Production_Files/Laser_Cut`](../01_Production_Files/Laser_Cut) — three designs: **CIRCUIT**, **PORTAL**, **LOGO ONLY**.

| | |
|---|---|
| Material | 5 mm opal (milky white) acrylic, Ø78 mm with key notch |
| Laser file | `*_LASER_mirrored.svg` — red hairline = cut, black fill = engrave |
| Engrave | The **back** face (towards the LEDs), about 0.2–0.3 mm deep; fine interval 0.05–0.08 mm |
| Order | Engrave first, then cut. Import at 1:1 (mm) |
| DXF | `SHARD_Acrylic_5mm_CUT.dxf` — outline only |

Front-view previews of each design are in [`Archive/Laser_Cut_Previews`](../Archive/Laser_Cut_Previews); do not laser those files.

<p align="center"><img src="images/acrylic_tops.jpg" width="600" alt="The three acrylic top designs"></p>
