# Archive

Files used to **design and generate** SHARD. None of them are needed to manufacture, assemble or teach with the beacon — the final outputs are in [`01_Production_Files`](../01_Production_Files).

| Folder | Contents | Notes |
|---|---|---|
| `PCB_Generation_Scripts/` | `make_pcb11.py`, `route11.py`, `finish11.py`, `logo_poly.py`, `params.json` | Generated, routed and finished PCB v3.1. Need KiCad 7’s `pcbnew` Python module; write into a `kicad/` folder in the current directory |
| `Enclosure_Generation/` | `shard_v74.py`, `build.py`, `params.json`, `reference_assembled/` | Parametric generator for body v7.4 (`manifold3d`, `trimesh`, `shapely`) |
| `3D_Assembly_Reference/` | Full assembly STEP (zipped, ~63 MB unzipped), 3MF, GLB, `parts/` | Whole device for CAD review; electronics other than case, PCB, ring and acrylic are placeholders |
| `Component_3D_Models/` | Charge/boost module STEP | |
| `Laser_Cut_Previews/` | Front-view SVGs, lit/unlit previews, `about.txt` per design | Previews only — do **not** send these to the laser |
| `Render_Tools/` | Blender scripts for the product renders | `make_textures.py` → `shots.py <hero|night|exploded|cutaway|tops> <preview|final>` → `post.py` |
| `Fonts/` | Audiowide, Orbitron Black | Used for logo lettering on PCB and case. SIL Open Font License 1.1 |
| `BOM_and_Netlist_CSV/` | Raw CSV exports | Superseded by the Excel workbook in `03_PCB_Documentation` |
