# 04 · Firmware — v3.1

Source: [`SHARD_ReflectIQ_v3_1/SHARD_ReflectIQ_v3_1.ino`](SHARD_ReflectIQ_v3_1/SHARD_ReflectIQ_v3_1.ino)

## Install the tools

1. Install **Arduino IDE 2** from arduino.cc.
2. *File › Preferences* (Mac: *Arduino IDE › Settings*) → *Additional boards manager URLs*:
   ```
   https://espressif.github.io/arduino-esp32/package_esp32_index.json
   ```
3. *Tools › Board › Boards Manager* → install **esp32 by Espressif Systems**.
4. *Tools › Manage Libraries* → install **Adafruit NeoPixel**.

## Board settings

| Setting | Value |
|---|---|
| Board | ESP32S3 Dev Module |
| USB CDC On Boot | Enabled |
| Flash Size | 4MB |
| Port | the new COM… / `/dev/cu.usbmodem…` port |

## Flash

1. Turn the rocker **OFF**, twist off the top and connect a USB-C **data** cable to the ESP32.
2. Click **Upload**.
3. Stuck on *Connecting…*? Hold **BOOT**, tap **RESET**, release **BOOT**, upload again, then press **RESET** once it finishes.

## Use the dashboard

1. Switch the beacon on.
2. On a phone, join Wi-Fi **ReflectIQ-SHARD**, password **reflectiq**.
3. The dashboard opens by itself. If not, browse to **http://192.168.4.1**.

| Control | What it does |
|---|---|
| Patterns | Solid, Strobe, Double flash, Beacon spin, Alternate, Breathe, Chase, SOS, Hazard, Off |
| Colours | Two custom colours used by the patterns |
| Brightness | 0–255 |
| Speed | Pattern speed |
| AUTO | Lights only when it is dark; set *Dark below* using the live light reading |

Settings are saved in flash and survive power cycles. First-boot defaults: solid colour, full brightness, AUTO off.

## Customise

| What | Where in the code |
|---|---|
| Wi-Fi name / password | `AP_SSID`, `AP_PASS` (password at least 8 characters) |
| Pins | `PIN_RING` (4), `PIN_LDR` (5), `PIN_LED` (7) |
| Default colours | `col1`, `col2` |
| Dark threshold default | `darkMv` (millivolts on GPIO5) |
| User LED behaviour | `userLed()` / `userLedLoop()` — use `millis()`, not `delay()`, so the dashboard stays responsive |

**Classroom tip:** give every beacon a unique `AP_SSID`, for example `ReflectIQ-SHARD-07`, so phones connect to the right one.

**Comfort and safety:** keep flashing patterns at **3 flashes per second or fewer**.
