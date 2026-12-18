# 03 · PCB documentation — SHARD PCB v3.1

| Top | Part placement |
|:---:|:---:|
| <img src="images/PCB_v3.1_top.png" width="340" alt="SHARD PCB v3.1 top"> | <img src="images/PCB_v3.1_placement.png" width="340" alt="SHARD PCB v3.1 part placement"> |

**Excel workbook:** [`SHARD_PCB_v3.1_Electronics.xlsx`](SHARD_PCB_v3.1_Electronics.xlsx) — sheets: *Electronics BOM* (parts, quantities, cost), *Pinout*, *Connectors*, *Netlist*, *Polarity & Checks*.

| | |
|---|---|
| Size | Ø73 mm round, 1.6 mm FR-4 |
| Layers | 2, GND pour on both sides |
| Assembly | 100 % through-hole |
| Mechanical | Notches at 52°, 128° and 270° for the ring ledges; rocker notch at −50°; 4 × M3 mounting posts |
| Design checks | KiCad 7 DRC: 0 errors, 0 unconnected ([report](DRC_report.txt)); minimum spacing 0.32 mm; copper-to-edge 0.72 mm |

## Schematic (block form)

```
 LiPo + ──[J1.1]──[F1 PTC]──┬──► U2 B+        (charge + boost)  5V ──[J2]── rocker ──► VSYS
                            │                                                    ├─► U1 5V   (+C2)
                          D1 ▲ 1N5822                                            ├─► J3.1 ring 5V (+C1)
                            │                                                    │
 LiPo − ──[J1.2]────────────┴──► U2 B−                    U1 GPIO4 ──[R2 330R]───┴─► J3.2 DIN
                                                          U1 GPIO7 ──[R3 220R]──►|── GND   (LED1)
                                                          U1 3V3 ──[J4: LDR]──┬── GPIO5
                                                                              └──[R1 10k]── GND
```

Full netlist: *Netlist* sheet of the workbook.

## Pinout

| ESP32-S3 GPIO | Net | Function |
|:---:|---|---|
| 4 | RING_DIN | WS2812B data through R2 (330 Ω) to J3.2 |
| 5 | LDR | Light-sensor divider (LDR to 3V3, R1 10 kΩ to GND). Brighter light → higher voltage |
| 7 | LED_A | User LED1 through R3 (220 Ω), HIGH = on, about 6 mA |
| 48 | — | On-board RGB LED of the Super Mini (`RGB_BUILTIN`) |

## Connectors

| Ref | Type | Pin 1 | Pin 2 | Pin 3 |
|---|---|---|---|---|
| J1 | Screw terminal 5.08 mm | Battery + (square) | Battery − | |
| J2 | JST-XH 2-pin | 5 V from U2 | VSYS (to rocker) | |
| J3 | JST-XH 3-pin | 5 V | DIN | GND |
| J4 | JST-XH 2-pin | 3V3 | GPIO5 | |

## Power

- **Charging:** through the USB-C port on U2 only.
- **Rail:** U2 boosts the 1S LiPo to 5 V. The rocker (J2) switches that 5 V to VSYS, which feeds the ESP32's 5 V pin and the LED ring. C1 (470 µF) buffers LED current peaks.
- **Current:** about 1.1 A at full white, 100 % brightness, with Wi-Fi on. Typical patterns at moderate brightness draw far less.

### Reverse-battery protection

The battery both charges and discharges through the same two wires, so a series diode would block charging.
Instead, **D1 sits across the battery, reverse-biased in normal use**. If the battery is connected backwards, D1 conducts, **F1 heats up and trips within a second or two**, and nothing else sees negative voltage. Fix the wiring and F1 resets by itself after it cools.

## Polarity on the board

| Part | Rule |
|---|---|
| D1 | Band (cathode) on the **square** pad |
| C1 | + leg on the **square** pad |
| LED1 | Long leg (anode) on the **round** pad; square pad is GND |
| J1 | Battery + on the **square** side |

## Electronics used (per beacon)

| Ref | Part | Value / spec | Qty |
|---|---|---|:---:|
| U1 | ESP32-S3 Super Mini (HW-747) | 23.5 × 18 mm, 2 × 9 pins | 1 |
| — | Female berg strip (cut to 2 × 9) | 2.54 mm | 2 |
| — | Male berg strip (ESP pins + 4 pins for U2) | 2.54 mm | 1 |
| U2 | USB-C 5 V 2 A charge + boost module | 25 × 20 mm | 1 |
| J1 | Screw terminal 2-pin | 5.08 mm | 1 |
| J2, J4 | JST-XH 2-pin header + plug | 2.50 mm | 2 |
| J3 | JST-XH 3-pin header + plug | 2.50 mm | 1 |
| — | JST-XH housings + crimps / pigtails | 2/3/2-pin | 3 |
| R1 | Resistor 10 kΩ ¼ W | LDR pull-down | 1 |
| R2 | Resistor 330 Ω ¼ W | Ring data | 1 |
| R3 | Resistor 220 Ω ¼ W | User LED | 1 |
| C1 | Electrolytic 470 µF 16 V | Radial 8 mm | 1 |
| C2 | Ceramic 100 nF (104) | 2.54 mm | 1 |
| D1 | Schottky 1N5822 | 3 A 40 V | 1 |
| F1 | PTC resettable fuse 1.85 A hold | RXEF185 / MF-R185 | 1 |
| LED1 | LED 5 mm | Any colour, diffused | 1 |
| LDR | Light-dependent resistor GL5528 | 5 mm, 2-pin | 1 |
| RING | WS2812B ring, 16 LEDs | 68 / 54 mm | 1 |
| SW | KCD11 rocker switch | 15 × 10 mm | 1 |
| BAT | 1S LiPo | max 50 × 34 × 10 mm | 1 |
| — | M3 × 6 screw + washer | | 4 |

Prices and shop links are in the workbook. Total listed parts ≈ ₹750 per beacon (excluding LiPo, PCB, print and acrylic).

## Design files

| Path | Contents |
|---|---|
| [`01_Production_Files/PCB`](../01_Production_Files/PCB) | Gerbers, JLCPCB zip and the final KiCad 7 project |
| [`images/`](images) | Top, placement and mirrored bottom renders |
| [`DRC_report.txt`](DRC_report.txt) | KiCad design-rule check: 0 errors, 0 unconnected |
| [`Archive/PCB_Generation_Scripts`](../Archive/PCB_Generation_Scripts) | Scripts that generated and routed the board (reference only) |
