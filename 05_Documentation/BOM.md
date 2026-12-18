# Bill of materials — SHARD v3.1

Prices are approximate Indian hobby-store prices (₹) at the time of design and will change. Links are suggestions; any equivalent part works.

| Ref | Qty | Part | Value / spec | Footprint | Approx ₹ | Notes |
|---|:---:|---|---|---|---:|---|
| U1 | 1 | [ESP32-S3 Super Mini (HW-747)](https://www.indianhobbycenter.com/products/esp32-s3-supermini-development-board-with-wifi-and-bluetooth-hw-747) | 23.5 x 18 mm  2 x 9 pins | `ESP32-S3_SuperMini_Berg_2x9_P2.54_15.24` | 469 | USB-C towards the right wall. Ring on GPIO4  LDR on GPIO5 |
| - | 2 | [Female berg strip 1x40 (cut 2 x 9 pins)](https://www.indianhobbycenter.com/products/2-54mm-1x40-pin-female-single-row-header-strip) | 2.54 mm  8.5 mm tall | — | 12 | ESP sits on these |
| - | 1 | [Male berg strip 1x40](https://www.indianhobbycenter.com/products/1x40-pin-2-54mm-pitch-male-berg-strip-break-away-header-straight) | 2.54 mm | — | 10 | 2 x 9 pins for the ESP + 4 single pins for U2 (plastic removed) |
| U2 | 1 | [Type-C 5V 2A charge + boost module](https://www.indianhobbycenter.com/products/type-c-usb-5v-2a-battery-power-bank-charging-discharging-boost-module) | 25 x 20 mm  pads B+ B- 5V GND (K unused) | `TypeC_5V2A_Charge_Boost_Module_25x20` | 79 | Mounted on 4 pins over the printed 3 mm spacer |
| J1 | 1 | Screw terminal 2-pin (KF301 / PBT) <br><sub>any local shop / Robu (KF301-2P 5.08)</sub> | 5.08 mm pitch | `TerminalBlock_2P_P5.08mm` | 5-10 | BATTERY: left (square) = +  right = - |
| J2 | 1 | [JST-XH 2-pin male header + plug](https://www.indianhobbycenter.com/products/2-pin-jst-xh-2515-rmc-male-connector-2-54mm-pitch-1-pc) | B2B-XH-A 2.50 mm | `JST_XH_B2B-XH-A_1x02_P2.50` | 2 | ROCKER SWITCH |
| J3 | 1 | [JST-XH 3-pin male header + plug](https://www.indianhobbycenter.com/products/3-pin-jst-xh-2515-rmc-male-connector-2-54mm-pitch-1-pc) | B3B-XH-A 2.50 mm | `JST_XH_B3B-XH-A_1x03_P2.50` | 2 | LED RING: 1 = 5V  2 = DIN  3 = GND |
| J4 | 1 | [JST-XH 2-pin male header + plug](https://www.indianhobbycenter.com/products/2-pin-jst-xh-2515-rmc-male-connector-2-54mm-pitch-1-pc) | B2B-XH-A 2.50 mm | `JST_XH_B2B-XH-A_1x02_P2.50` | 2 | LDR (raw 2-pin  no polarity) |
| - | 3 | JST-XH female housings + crimps (or ready pigtails) <br><sub>same listings</sub> | 2/3/2-pin | — | - | Pre-crimped XH pigtails save time |
| R1 | 1 | [Resistor 10k 1/4 W](https://www.indianhobbycenter.com/products/10k-ohm-carbon-film-resistors-0-25-watt-tolerance-5) | LDR pull-down | `R_Axial_P7.62mm_Horizontal` | 6 |  |
| R2 | 1 | [Resistor 330R 1/4 W](https://www.indianhobbycenter.com/products/330e-ohm-resistor-film-resistors-0-25-watt-tolerance-5) | ring data series | `R_Axial_P7.62mm_Horizontal` | 6 |  |
| R3 | 1 | [Resistor 220R 1/4 W](https://www.indianhobbycenter.com/products/220e-ohm-resistor-film-resistors-0-25-watt-tolerance-5) | user LED series | `R_Axial_P7.62mm_Horizontal` | 6 | ~6 mA from GPIO7 (red/yellow LED) |
| LED1 | 1 | LED 5 mm 2-leg (your colour) <br><sub>any shop</sub> | diffused recommended | `LED_D5.0mm_EdgeBend_145deg` | 2 | Long leg (anode) = round pad. Bend 90 deg into the side window |
| C1 | 1 | [Electrolytic 470 uF 16 V](https://www.indianhobbycenter.com/products/470uf-16v-electrolytic-capacitor) | radial 8 mm  max 12 mm tall | `CP_Radial_D8.0mm_P3.50mm` | 6 | 5 V rail bulk cap (+ on square pad) |
| C2 | 1 | Ceramic 100 nF (104) <br><sub>any shop</sub> | 2.54 mm pitch | `C_Disc_P2.54mm` | 1 | At the ESP 5 V pin |
| D1 | 1 | [Schottky 1N5822](https://www.indianhobbycenter.com/products/1n5822-schottky-barrier-diode) | 3 A 40 V  DO-201AD  standing | `D_DO-201AD_P5.08mm_Vertical` | 10 | Reverse-battery protection with F1. Band (cathode) on the square pad |
| F1 | 1 | PTC resettable fuse 1.85 A hold (RXEF185 / MF-R185) <br><sub>Robu / local (not on IHC)</sub> | radial 5.1 mm | `Fuse_PTC_Radial_P5.10mm` | 10-20 | 1.6 A (RXEF160) also OK |
| LDR | 1 | [LDR 5 mm (GL5528)](https://www.indianhobbycenter.com/products/ldr-light-dependent-resistor-5mm) | raw 2-pin | on wires to J4 | 5 | Push into the side window  hot glue |
| RING | 1 | [WS2812B ring 16 LEDs](https://www.indianhobbycenter.com/products/16bit-ws2812b-5050-rgb-led-built-in-full-color-driving-lights-circular-development-board) | 68 / 54 mm | — | 99 |  |
| SW | 1 | KCD11 rocker SPST <br><sub>local / IHC</sub> | 15 x 10 mm | — | 9 |  |
| BAT | 1 | 1S LiPo <br><sub>Amazon</sub> | max 50 x 34 x 10 mm | — | - | Bare wires into the screw terminal |
| - | 4 | M3 x 6 self-tapping screw + M3 washer <br><sub>local</sub> |  | — | - | PCB to posts |
| PCB | 1 | SHARD PCB v3.1 <br><sub>Gerbers/SHARD_v3.1_Gerbers_for_JLCPCB.zip</sub> | 2-layer FR-4 1.6 mm  dia 73 mm | — | - |  |

## Also needed

- 3D-printed body, bezel and 3 mm module spacer (see [`MANUFACTURING.md`](MANUFACTURING.md))
- 5 mm opal acrylic top plate, Ø78 mm, laser cut and engraved
- Hot glue, solder wire, a USB-C **data** cable

Full workbook with pinout, connectors and netlist: [`03_PCB_Documentation/SHARD_PCB_v3.1_Electronics.xlsx`](../03_PCB_Documentation/SHARD_PCB_v3.1_Electronics.xlsx)
