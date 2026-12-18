# 02 · Course slides

Eight one-hour sessions plus an introduction, for students aged 11–14 (Grade 6–8). Every student builds their own SHARD.

Each session comes as **PowerPoint (`.pptx`)** and **PDF**. The PowerPoint files include the teacher’s **speaker notes** for every slide. The slides are full-slide images, so the layout is fixed; an editable version is kept by CreatED.

| Day | Session | Files | Focus |
|:---:|---|---|---|
| 0 | Course introduction | [PPTX](Day0_Course_Introduction.pptx) · [PDF](Day0_Course_Introduction.pdf) | What SHARD is, the 8-day plan, safety rules, what to bring |
| 1 | Setup and first blink | [PPTX](Day1_Setup_and_First_Blink.pptx) · [PDF](Day1_Setup_and_First_Blink.pdf) | Arduino IDE 2 + ESP32 boards, connect, blink the on-board LED |
| 2 | Electricity and the LED ring | [PPTX](Day2_Electricity_and_LED_Ring.pptx) · [PDF](Day2_Electricity_and_LED_Ring.pdf) | Volts/amps/ohms, polarity, resistors, WS2812 LEDs, colours |
| 3 | Light sensor and patterns | [PPTX](Day3_Light_Sensor_and_Patterns.pptx) · [PDF](Day3_Light_Sensor_and_Patterns.pdf) | LDR divider, Serial Monitor, auto-on, strobe/breathe/chase |
| 4 | Soldering practice | [PPTX](Day4_Soldering_Practice.pptx) · [PDF](Day4_Soldering_Practice.pdf) | Safety, tools, good joints, practice board, peer check |
| 5 | Solder the SHARD PCB | [PPTX](Day5_Solder_the_SHARD_PCB.pptx) · [PDF](Day5_Solder_the_SHARD_PCB.pdf) | Part map, soldering order, polarity, meter checks |
| 6 | Assemble the beacon | [PPTX](Day6_Assemble_the_Beacon.pptx) · [PDF](Day6_Assemble_the_Beacon.pdf) | LiPo safety, connectors, case, acrylic, first power-on |
| 7 | Flash, control and test | [PPTX](Day7_Flash_Control_and_Test.pptx) · [PDF](Day7_Flash_Control_and_Test.pdf) | Firmware, phone dashboard, test checklist, charging |
| 8 | Showcase and doubt solving | [PPTX](Day8_Showcase_and_Doubt_Solving.pptx) · [PDF](Day8_Showcase_and_Doubt_Solving.pdf) | Presentations, feedback, open questions — no teaching |

## Session timings

<details>
<summary><b>Day 1 — Setup and first blink</b></summary>

| Min | Activity |
|---|---|
| 0–5 | Welcome and today’s goal |
| 5–15 | What is a microcontroller? Meet the ESP32-S3 Super Mini |
| 15–35 | Install Arduino IDE 2 and the ESP32 boards |
| 35–45 | Connect: cable, board and port settings |
| 45–55 | First program: blink `RGB_BUILTIN` |
| 55–60 | Recap |
</details>

<details>
<summary><b>Day 2 — Electricity and the LED ring</b></summary>

| Min | Activity |
|---|---|
| 0–5 | Recap |
| 5–20 | Volts, amps and ohms (water-pipe analogy) |
| 20–30 | LEDs and resistors |
| 30–40 | WS2812 smart LEDs |
| 40–55 | Wire the ring to GPIO4 and code colours and a chase |
| 55–60 | Recap |

Instructor prep: solder header pins on each ESP32 and a 3-wire lead on each ring before this session.
</details>

<details>
<summary><b>Day 3 — Light sensor and patterns</b></summary>

| Min | Activity |
|---|---|
| 0–5 | Recap |
| 5–15 | How an LDR works |
| 15–25 | Read the light level in the Serial Monitor |
| 25–35 | Auto-on in the dark with `if` / `else` |
| 35–50 | Strobe, breathe and chase patterns |
| 50–60 | Design your own pattern and recap |
</details>

<details>
<summary><b>Day 4 — Soldering practice</b></summary>

| Min | Activity |
|---|---|
| 0–10 | Safety briefing |
| 10–15 | Tools |
| 15–25 | Demo: making a good joint |
| 25–50 | Practice board: resistors, an LED, header pins, a wire |
| 50–57 | Peer inspection |
| 57–60 | Clean-up |
</details>

<details>
<summary><b>Day 5 — Solder the SHARD PCB</b></summary>

| Min | Activity |
|---|---|
| 0–5 | Safety refresh |
| 5–15 | Tour of the PCB |
| 15–45 | Solder from shortest to tallest |
| 45–55 | Visual and multimeter checks |
| 55–60 | Recap |
</details>

<details>
<summary><b>Day 6 — Assemble the beacon</b></summary>

| Min | Activity |
|---|---|
| 0–5 | LiPo safety |
| 5–15 | Parts check |
| 15–30 | Connect battery, switch, sensor and ring |
| 30–45 | Fit the PCB and ring into the case |
| 45–55 | Acrylic and bezel |
| 55–60 | First power-on |
</details>

<details>
<summary><b>Day 7 — Flash, control and test</b></summary>

| Min | Activity |
|---|---|
| 0–5 | Recap |
| 5–15 | Flash the SHARD firmware (rename the Wi-Fi first) |
| 15–25 | Connect a phone |
| 25–40 | Dashboard tour |
| 40–50 | Test checklist |
| 50–60 | Charging rules and presentation planning |
</details>

<details>
<summary><b>Day 8 — Showcase and doubt solving</b></summary>

| Min | Activity |
|---|---|
| 0–5 | Set up beacons and dashboards |
| 5–40 | Presentations, 2–3 minutes each |
| 40–55 | Doubt-solving corner |
| 55–60 | Certificates and goodbye |
</details>

## Per-student materials

One SHARD kit (see [the electronics workbook](../03_PCB_Documentation/SHARD_PCB_v3.1_Electronics.xlsx)), a laptop with permission to install software, a USB-C data cable, and a notebook.
Days 2–3 also need a breadboard, jumper wires, an LDR and a 10 kΩ resistor.
