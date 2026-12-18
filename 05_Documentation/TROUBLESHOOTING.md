# Troubleshooting

## Programming

| Problem | Fix |
|---|---|
| No port appears | Use a USB-C **data** cable (many are charge-only); try another USB port |
| Stuck on *Connecting…* | Hold BOOT, tap RESET, release BOOT, upload again; press RESET afterwards |
| *ESP32S3 Dev Module* missing | Check the boards-manager URL, reinstall **esp32 by Espressif Systems** |
| Uploaded but nothing happens | Press RESET; check *USB CDC On Boot* is **Enabled** |
| `Adafruit_NeoPixel.h: No such file` | Install **Adafruit NeoPixel** from the Library Manager |

## Hardware

| Problem | Check |
|---|---|
| Nothing powers on | Battery charged? Rocker ON? J2 plugged in? Battery wires tight in J1? |
| Board dead after connecting battery | Battery reversed → F1 tripped. Fix the wires, wait a minute for F1 to reset |
| Ring dark, ESP32 on | J3 wire order (5V, DIN, GND); R2 joint; correct firmware pin (GPIO4) |
| Only some LEDs light | Damaged LED in the chain or a weak DIN joint before it |
| AUTO never turns on / off | Watch the live light reading on the dashboard and adjust *Dark below*; check J4 and R1 |
| LED1 never lights | Long leg must be in the round pad; check R3 |
| Ring flickers or ESP resets at high brightness | Low battery; check C1 joints; lower brightness |

## Wi-Fi

| Problem | Fix |
|---|---|
| Can’t find *ReflectIQ-SHARD* | Wait 5 s after power-on; move closer |
| Phone says “no internet” and disconnects | Choose *stay connected* — the beacon has its own network with no internet |
| Page doesn’t open | Browse to `http://192.168.4.1` |
| Many beacons in one room | Give each a unique `AP_SSID` in the firmware |
