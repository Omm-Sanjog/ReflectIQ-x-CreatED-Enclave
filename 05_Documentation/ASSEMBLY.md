# Assembly guide — SHARD v3.1

Time: about 1 hour of soldering and 30 minutes of assembly.
Read [`SAFETY.md`](SAFETY.md) first.

<p align="center"><img src="images/shard_exploded.jpg" width="420" alt="Exploded view of SHARD"></p>

## Tools

Soldering iron (about 330–350 °C) and stand · solder wire · flush cutters · multimeter with continuity beep · small Phillips screwdriver · hot-glue gun · safety glasses.

## 1. Check the parts

Lay out every part from the [BOM](BOM.md). Check the printed body, bezel and 3 mm module spacer, and peel the protective film off the acrylic top.

## 2. Solder the PCB — shortest parts first

Short parts first means the board lies flat while you solder.

| Step | Parts | Watch out |
|:---:|---|---|
| 1 | R1 10 kΩ, R2 330 Ω, R3 220 Ω | Either way round |
| 2 | C2 100 nF | Either way round |
| 3 | LED1 | **Long leg (anode) in the round pad**; square pad is GND. Leave the legs long |
| 4 | D1 1N5822 | **Band (cathode) on the square pad**, matching the print |
| 5 | F1 PTC fuse | Either way round |
| 6 | C1 470 µF | **+ leg in the square pad**; stripe is − |
| 7 | J2, J3, J4 JST-XH | Match the outline printed on the board |
| 8 | J1 screw terminal | Openings face the board edge |
| 9 | Female headers for U1 | Plug the ESP32 in while soldering so they stay straight, then remove it |
| 10 | U2 charge module | 4 single pins (B+, B−, 5V, GND) through the 3 mm spacer; the K pad is not used |

Tips: solder one leg, check the part is flat, then solder the rest. Keep each joint to 3–4 seconds.

## 3. Check the board

With the ESP32 **removed** and **no battery**, set the multimeter to continuity:

| Probes | Expect |
|---|---|
| 5V ↔ GND | No steady beep (a short beep while C1 charges is fine) |
| 3V3 ↔ GND | No steady beep |
| Two GND points | Beep |

Look for solder bridges between header pins, and check D1, C1 and LED1 are the right way round.

## 4. Wire the connectors

| Connector | Plug in | Notes |
|---|---|---|
| J1 | LiPo: **red to + (square side)**, black to − | Rocker OFF. Tighten and tug-test |
| J2 | Rocker switch | |
| J3 | LED ring: 1 = 5V, 2 = DIN, 3 = GND | Wire order must match |
| J4 | LDR | No polarity |

Plug the ESP32 into its headers with the USB-C end matching the outline on the PCB.

## 5. Fit into the case

1. Line up the 3 PCB notches with the 3 ledges inside the body, and the rocker notch with the switch opening.
2. Slide the PCB down past the ledges and fix it with **4 × M3 × 6** screws and washers. Snug, not tight.
3. Push the LDR head into the side window from inside and add a dot of hot glue.
4. Bend LED1 90° so its head sits in the upper-left window.
5. Rest the LED ring on the 3 ledges and fix it with 3 small dots of hot glue.

The gap between the ring and the acrylic is intentional: it lets the light spread so the top glows evenly instead of showing 16 dots.

<p align="center"><img src="images/shard_cutaway.jpg" width="520" alt="Cutaway showing the ring above the PCB"></p>

## 6. Close the top

Drop the acrylic plate into the bezel, place the bezel on the body and twist about **25°** until it locks. Twist back to open.

## 7. First power-on

Switch the rocker ON. If firmware is already loaded the ring lights up; otherwise flash it next ([`04_Firmware`](../04_Firmware)).
Smell, heat or smoke: switch OFF immediately and check the battery polarity and C1.
