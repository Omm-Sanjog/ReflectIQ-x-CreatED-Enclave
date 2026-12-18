# Changelog

## Repository v1.0 — December 2026
- Reorganised into `01_Production_Files`, `02_Course_PPT`, `03_PCB_Documentation`, `04_Firmware`, `05_Documentation` and `Archive`.
- Added the 9 course decks (PowerPoint with speaker notes + PDF).
- Added `SHARD_PCB_v3.1_Electronics.xlsx` (parts and quantities, pinout, connectors, netlist, polarity checks).

## Hardware v3.1
- **PCB v3.1:** LED1, a programmable 5 mm user LED on GPIO7 through R3 (220 Ω), visible through a side window.
- **Firmware v3.1:** `userLed()` / `userLedLoop()` hooks for LED1.
- **Enclosure v7.4:** user-LED window re-opened at 145°; LDR window at 35°.

## Hardware v3.0
- ESP32-S3 Super Mini on female headers.
- Reverse-battery protection: D1 1N5822 across the battery + F1 PTC fuse in series.
- Battery on a 5.08 mm screw terminal; switch, ring and LDR on JST-XH connectors.
- LDR with 10 kΩ pull-down (R1); 470 µF bulk (C1) and 100 nF decoupling (C2).
- AUTO dark mode in firmware.

## Hardware v2.x
- Type-C charge + boost module on a 3 mm spacer; JST-XH connectors.
- v2.1: PCB notches at 52°/128°/270° so the board slides past the ring ledges.

## Enclosure v7.x
- v7: final low-poly SHARD shape, twist-lock bezel, 5 mm opal acrylic top.
- v7.1–7.4: internal changes only (ring ledges, neck widened to Ø73.8 mm, sensor and LED windows).
