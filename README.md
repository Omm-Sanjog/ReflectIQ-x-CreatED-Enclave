<div align="center">

<img src="05_Documentation/images/reflectiq_logo.svg" alt="ReflectIQ" width="360">

```
   ____  _   _    _    ____  ____
  / ___|| | | |  / \  |  _ \|  _ \       a glowing night-safety beacon
  \___ \| |_| | / _ \ | |_) | | | |      for school bags, by ReflectIQ
   ___) |  _  |/ ___ \|  _ <| |_| |
  |____/|_| |_/_/   \_\_| \_\____/       ESP32-S3  ·  16 × WS2812B  ·  1S LiPo
```

**SHARD** is a small, rechargeable, 3D-printed light beacon that clips to a school bag and glows when it gets dark, so that drivers notice the person carrying it much earlier.
It is also a complete hands-on maker kit: students solder the PCB, assemble the case, flash the firmware and control it from their phone.

![Hardware](https://img.shields.io/badge/hardware-PCB%20v3.1-F26B1D?style=flat-square)
![Enclosure](https://img.shields.io/badge/enclosure-v7.4-F26B1D?style=flat-square)
![Firmware](https://img.shields.io/badge/firmware-v3.1-16130F?style=flat-square)
![MCU](https://img.shields.io/badge/MCU-ESP32--S3%20Super%20Mini-16130F?style=flat-square)
![KiCad](https://img.shields.io/badge/KiCad-7-16130F?style=flat-square)
![DRC](https://img.shields.io/badge/DRC-0%20errors-2E7D32?style=flat-square)

<img src="05_Documentation/images/shard_hero.jpg" alt="3D render of the SHARD beacon, orange body with black bezel and white acrylic top" width="720">

</div>

---

## Contents

- [Highlights](#highlights)
- [Gallery](#gallery)
- [How it works](#how-it-works)
- [Repository layout](#repository-layout)
- [Quick start](#quick-start)
- [Hardware](#hardware)
- [Firmware and dashboard](#firmware-and-dashboard)
- [Bill of materials](#bill-of-materials)
- [Manufacturing](#manufacturing)
- [8-session maker course](#8-session-maker-course)
- [Safety](#safety)
- [Known limitations](#known-limitations)
- [Roadmap](#roadmap)
- [Credits](#credits)
- [License](#license)

---

## Highlights

| | |
|---|---|
| **Bright and visible** | 16 addressable WS2812B LEDs behind a 5 mm opal acrylic top that diffuses them into one smooth glow |
| **Turns itself on** | An LDR light sensor switches the beacon on when it gets dark (AUTO mode) |
| **Phone control** | Built-in Wi-Fi hotspot and web dashboard: 10 warning patterns, 2 custom colours, brightness and speed |
| **Rechargeable** | 1S LiPo with a USB-C charge and 5 V boost module |
| **Protected** | Reverse-battery protection (Schottky crowbar + resettable PTC fuse) |
| **Kit-friendly** | 2-layer, 100 % through-hole PCB, JST-XH connectors, screw-terminal battery, socketed ESP32 |
| **Personal** | Three laser-engraved top designs and a spare user LED on its own GPIO for your own code |

## Gallery

| Glowing at night | Exploded view | Cutaway |
|:---:|:---:|:---:|
| <img src="05_Documentation/images/shard_night.jpg" width="260" alt="SHARD glowing at night"> | <img src="05_Documentation/images/shard_exploded.jpg" width="260" alt="Exploded view of SHARD"> | <img src="05_Documentation/images/shard_cutaway.jpg" width="260" alt="Cutaway of SHARD"> |

| Acrylic top designs: Circuit · Portal · Logo | PCB v3.1 |
|:---:|:---:|
| <img src="05_Documentation/images/acrylic_tops.jpg" width="420" alt="Three acrylic top designs glowing"> | <img src="05_Documentation/images/pcb_top.png" width="300" alt="SHARD PCB v3.1 top view"> |

> All product images are 3D renders made from the files in this repository (scripts in [`Archive/Render_Tools`](Archive/Render_Tools)).

## How it works

```
                 ┌────────────────────── SHARD ──────────────────────┐
   USB-C ───────►│ U2 charge + boost ──5V──[J2 rocker]──► 5 V rail   │
                 │      ▲  B+/B-                            │         │
   1S LiPo ─[J1]─┼─[F1]─┘  (D1 across battery)              ├─► U1 ESP32-S3 Super Mini
                 │                                          └─► J3 LED ring 5 V (+C1)
                 │                                                     │
                 │  GPIO4 ──[R2 330 Ω]──► J3 DIN ──► 16 × WS2812B ring │
                 │  GPIO5 ◄── LDR (J4) + 10 kΩ pull-down (R1)          │
                 │  GPIO7 ──[R3 220 Ω]──► LED1 (user LED)              │
                 │  Wi-Fi AP "ReflectIQ-SHARD" ──► phone dashboard     │
                 └─────────────────────────────────────────────────────┘
```

1. The LiPo is charged by the USB-C module, which also boosts it to 5 V.
2. The rocker switch connects the 5 V rail to the ESP32 and the LED ring.
3. The ESP32 reads the LDR. In AUTO mode the ring only lights below your "dark" threshold.
4. Patterns and colours are set from any phone through the beacon's own Wi-Fi hotspot and saved in flash.

## Repository layout

```
ReflectIQ-x-CreatED-Enclave/
├── README.md                     ← you are here
├── LICENSE                       © CreatED, all rights reserved
├── CHANGELOG.md
│
├── 01_Production_Files/          everything needed to manufacture one beacon
│   ├── PCB/                      Gerbers + JLCPCB zip, final KiCad project
│   ├── 3D_Print/                 body, bezel, module spacer (STL)
│   └── Laser_Cut/                3 acrylic top designs (SVG + DXF)
│
├── 02_Course_PPT/                9 session decks (PowerPoint + PDF) with speaker notes
│
├── 03_PCB_Documentation/         pinout, connections, nets, polarity, power
│   └── SHARD_PCB_v3.1_Electronics.xlsx   parts + qty, pinout, connectors, netlist
│
├── 04_Firmware/                  Arduino sketch for the ESP32-S3 Super Mini
│
├── 05_Documentation/             assembly, firmware, manufacturing, BOM, safety, troubleshooting
│
└── Archive/                      generation scripts and reference files (not needed to build)
```

## Quick start

1. **Order the PCB** — upload [`SHARD_v3.1_Gerbers_for_JLCPCB.zip`](01_Production_Files/PCB/SHARD_v3.1_Gerbers_for_JLCPCB.zip) to any PCB fab (2 layers, 1.6 mm).
2. **Print the case** — [`SHARD_Body_v7.4.stl`](01_Production_Files/3D_Print), [`SHARD_Bezel_v7.stl`](01_Production_Files/3D_Print) and the 3 mm module spacer.
3. **Laser-cut the top** — pick a design from [`01_Production_Files/Laser_Cut`](01_Production_Files/Laser_Cut) (5 mm opal acrylic).
4. **Buy the parts** — see [`03_PCB_Documentation/SHARD_PCB_v3.1_Electronics.xlsx`](03_PCB_Documentation/SHARD_PCB_v3.1_Electronics.xlsx).
5. **Solder and assemble** — follow [`05_Documentation/ASSEMBLY.md`](05_Documentation/ASSEMBLY.md).
6. **Flash the firmware** — see [`04_Firmware`](04_Firmware), then join the Wi-Fi **ReflectIQ-SHARD** (password `reflectiq`) and open `http://192.168.4.1`.

## Hardware

**PCB v3.1** — Ø73 mm, 2-layer FR-4, through-hole only, 3 notches so it slides past the ring ledges in the case. KiCad DRC: **0 errors, 0 unconnected**.

| Ref | Part | Purpose |
|---|---|---|
| U1 | ESP32-S3 Super Mini on female headers | Controller, Wi-Fi |
| U2 | USB-C 5 V 2 A charge + boost module (on 3 mm spacer) | Charges the LiPo, makes 5 V |
| J1 | 2-pin 5.08 mm screw terminal | Battery |
| J2 / J3 / J4 | JST-XH 2 / 3 / 2-pin | Rocker switch / LED ring / LDR |
| R1 / R2 / R3 | 10 kΩ / 330 Ω / 220 Ω | LDR pull-down / ring data / user LED |
| C1 / C2 | 470 µF 16 V / 100 nF | 5 V bulk / ESP decoupling |
| D1 + F1 | 1N5822 + PTC fuse | Reverse-battery protection |
| LED1 | 5 mm LED | Programmable user LED |

**Pinout**

| GPIO | Function |
|---|---|
| 4 | LED ring data (through R2 330 Ω) |
| 5 | LDR input (analog, divider with R1) |
| 7 | User LED1 (HIGH = on) |
| 48 | On-board RGB LED of the ESP32-S3 Super Mini |

Full PCB documentation: [`03_PCB_Documentation`](03_PCB_Documentation).

## Firmware and dashboard

| | |
|---|---|
| Board setting | **ESP32S3 Dev Module**, USB CDC On Boot **Enabled**, Flash **4 MB** |
| Library | Adafruit NeoPixel |
| Wi-Fi | `ReflectIQ-SHARD` / `reflectiq` → `http://192.168.4.1` (captive portal) |
| Patterns | Solid · Strobe · Double flash · Beacon spin · Alternate · Breathe · Chase · SOS · Hazard · Off |
| Controls | 2 custom colours, brightness, speed, AUTO dark mode with a live light reading |
| Storage | Settings are saved in flash and restored on power-up |

Full guide: [`04_Firmware`](04_Firmware).

## Bill of materials

About 25 parts, all available from Indian hobby stores. The listed parts cost roughly ₹750 per beacon at hobby-store prices, not counting the LiPo, PCB, print and acrylic.
Excel workbook (parts, qty, cost, pinout, connectors, netlist): [`03_PCB_Documentation/SHARD_PCB_v3.1_Electronics.xlsx`](03_PCB_Documentation/SHARD_PCB_v3.1_Electronics.xlsx) · Web view: [`05_Documentation/BOM.md`](05_Documentation/BOM.md).

## Manufacturing

| Item | Source files | Notes |
|---|---|---|
| PCB | `01_Production_Files/PCB` | 2 layers, 1.6 mm, any colour |
| Body + bezel | `01_Production_Files/3D_Print` | Single-piece prints |
| Top plate | `01_Production_Files/Laser_Cut` | 5 mm opal acrylic, engrave the back face |

See [`05_Documentation/MANUFACTURING.md`](05_Documentation/MANUFACTURING.md).

## 8-session maker course

SHARD is designed to be built by students aged 11–14 over **eight one-hour sessions**, one kit per student:

| Day | Session |
|:---:|---|
| 0 | Course introduction |
| 1 | Setup and first blink |
| 2 | Electricity and the LED ring |
| 3 | Light sensor and warning patterns |
| 4 | Soldering practice |
| 5 | Solder the SHARD PCB |
| 6 | Assemble the beacon |
| 7 | Flash, control and test |
| 8 | Showcase and doubt solving |

Slides (PowerPoint and PDF, with speaker notes), session timings and materials: [`02_Course_PPT`](02_Course_PPT).

## Safety

Soldering irons are hot and LiPo batteries store a lot of energy. Adult supervision is required for students.
Read [`05_Documentation/SAFETY.md`](05_Documentation/SAFETY.md) before building. Flashing patterns are limited to **3 flashes per second or fewer**.

## Known limitations

- **ESP32-S3 Super Mini row spacing** — the footprint assumes 15.24 mm between the two header rows. Measure your boards before ordering PCBs.
- **Do not power from two USB ports at once** — keep the rocker **OFF** while the ESP32's own USB-C is connected. Charge only through the module's USB-C.
- **Battery life** — full white at 100 % brightness with Wi-Fi draws about 1.1 A (roughly 1.5–2 h on a 2000 mAh cell). AUTO mode and lower brightness extend this a lot.
- **Shared Wi-Fi name** — in a classroom, give each beacon a unique `AP_SSID` in the firmware.

## Roadmap

- [ ] Unique Wi-Fi name per device (from the chip ID)
- [ ] Battery-level reading on the dashboard
- [ ] Motion-triggered flashing with an IMU
- [ ] Deep-sleep in daylight for longer battery life

## Credits

Designed and developed by **Omm Sanjog Barik** ([@Omm-Sanjog](https://github.com/Omm-Sanjog)) — Hardware Mentor & Embedded Systems Developer at **CreatED**.

<img src="05_Documentation/images/created_logo.svg" alt="CreatED" height="40">

Third-party: [Adafruit NeoPixel](https://github.com/adafruit/Adafruit_NeoPixel) (LGPL-3.0), [Arduino-ESP32](https://github.com/espressif/arduino-esp32) (LGPL-2.1), fonts Audiowide and Orbitron (SIL Open Font License 1.1).

## License

© 2026 CreatED. All rights reserved. See [`LICENSE`](LICENSE).
