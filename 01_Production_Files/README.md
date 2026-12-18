# 01 · Production files

Everything needed to manufacture one SHARD beacon. Nothing else in the repo is required to build it.

```
01_Production_Files/
├── PCB/
│   ├── SHARD_v3.1_Gerbers_for_JLCPCB.zip   ← upload this to the PCB fab
│   ├── Gerbers/                             individual Gerber + drill files
│   └── KiCad_Project/                       final board (KiCad 7) + footprint library
├── 3D_Print/
│   ├── SHARD_Body_v7.4.stl
│   ├── SHARD_Bezel_v7.stl
│   └── SHARD_Module_Spacer_3mm.stl
└── Laser_Cut/
    ├── LASER_NOTES.txt
    ├── Design_1_CIRCUIT/
    ├── Design_2_PORTAL/
    └── Design_3_LOGO_ONLY/
```

| Part | File(s) | Spec |
|---|---|---|
| PCB | `PCB/SHARD_v3.1_Gerbers_for_JLCPCB.zip` | 2 layers, FR-4 1.6 mm, Ø73 mm round, through-hole, any colour |
| Body | `3D_Print/SHARD_Body_v7.4.stl` | Single piece. PLA+ or PETG, 0.2 mm layers, 3–4 walls, 20–25 % infill |
| Bezel | `3D_Print/SHARD_Bezel_v7.stl` | Single piece, twist-lock (25°) |
| Module spacer | `3D_Print/SHARD_Module_Spacer_3mm.stl` | Raises the charge module 3 mm |
| Acrylic top | `Laser_Cut/Design_*/…_LASER_mirrored.svg` | 5 mm opal acrylic, Ø78 mm. Red hairline = cut, black = engrave the **back** face. 1:1 mm |
| Acrylic outline | `Laser_Cut/Design_*/SHARD_Acrylic_5mm_CUT.dxf` | Outline only, for CNC / other lasers |

**Before ordering PCBs:** measure the row spacing of your ESP32-S3 Super Mini boards — the footprint assumes 15.24 mm.

Detailed instructions: [`05_Documentation/MANUFACTURING.md`](../05_Documentation/MANUFACTURING.md).
