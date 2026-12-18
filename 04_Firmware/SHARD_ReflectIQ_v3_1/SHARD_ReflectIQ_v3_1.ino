/*
  ____  _   _    _    ____  ____    ____       __ _           _   ___ ___
 / ___|| | | |  / \  |  _ \|  _ \  |  _ \ ___ / _| | ___  ___| |_|_ _/ _ \
 \___ \| |_| | / _ \ | |_) | | | | | |_) / _ \ |_| |/ _ \/ __| __|| | | | |
  ___) |  _  |/ ___ \|  _ <| |_| | |  _ <  __/  _| |  __/ (__| |_ | | |_| |
 |____/|_| |_/_/   \_\_| \_\____/  |_| \_\___|_| |_|\___|\___|\__|___\__\_\

  SHARD pedestrian beacon - firmware v3.1 for PCB v3.1  (CreatED)
  Board : ESP32-S3 Super Mini   (Arduino: "ESP32S3 Dev Module", USB CDC On Boot: Enabled, Flash 4MB)
  Needs : Adafruit NeoPixel library

  - Wi-Fi hotspot "ReflectIQ-SHARD" (password reflectiq) -> dashboard opens by itself (or http://192.168.4.1)
  - 10 warning patterns, 2 custom colours, brightness, speed
  - AUTO mode: ring only lights when it is dark (raw LDR on J4 + 10k pull-down R1)
  - Default on first boot: solid yellow, full brightness, AUTO off. Settings are saved.

  Pins (PCB v3.1):  GPIO4 -> R2 330R -> J3 DIN (LED ring)      GPIO5 <- LDR divider (J4 + R1)
                    GPIO7 -> R3 220R -> LED1 (your 2-leg LED in the side window, HIGH = on)
*/
#include <WiFi.h>
#include <WebServer.h>
#include <DNSServer.h>
#include <Preferences.h>
#include <Adafruit_NeoPixel.h>

#define PIN_RING 4
#define PIN_LDR  5
#define PIN_LED  7                          // user LED1 (HIGH = on). Free for your own code.
#define NUM_LEDS 16
const char* AP_SSID = "ReflectIQ-SHARD";
const char* AP_PASS = "reflectiq";          // min 8 characters

Adafruit_NeoPixel ring(NUM_LEDS, PIN_RING, NEO_GRB + NEO_KHZ800);
WebServer server(80);
DNSServer dns;
Preferences prefs;

uint8_t  mode = 0, bright = 255, speed = 5;
uint32_t col1 = 0xFFC800, col2 = 0xFF0000;
bool     autoMode = false;                  // true = light only in the dark
uint16_t darkMv = 700;                      // LDR node below this (mV) = dark  (brighter light -> higher mV)
bool dirty = false, isDark = false; unsigned long lastChange = 0; int ldrMv = 0;

const char PAGE[] PROGMEM = R"rawliteral(
<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ReflectIQ</title><style>
body{margin:0;font-family:system-ui,sans-serif;background:#0b0f14;color:#e8eef5}
.w{max-width:420px;margin:auto;padding:18px}
h1{font-size:24px;letter-spacing:3px;margin:4px 0}h1 b{color:#ffc800}
.sub{color:#7d8a99;font-size:12px;margin-bottom:16px;letter-spacing:1px}
.card{background:#121923;border:1px solid #1f2a37;border-radius:14px;padding:14px;margin-bottom:12px}
.lbl{font-size:11px;letter-spacing:2px;color:#7d8a99;margin-bottom:10px;text-transform:uppercase}
.g{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
button{background:#0b0f14;color:#e8eef5;border:1px solid #2a3747;border-radius:10px;padding:13px 4px;font-size:13px}
button.on{border-color:#ffc800;color:#ffc800;box-shadow:0 0 14px #ffc80055}
.sw{display:flex;gap:9px;flex-wrap:wrap;margin-top:12px}
.sw i{width:32px;height:32px;border-radius:50%;border:2px solid #2a3747;cursor:pointer}
.row{display:flex;align-items:center;gap:10px;margin:8px 0}
input[type=color]{width:58px;height:42px;border:none;background:none;padding:0}
input[type=range]{flex:1;accent-color:#ffc800}
.v{width:52px;text-align:right;color:#ffc800}
</style></head><body><div class="w">
<h1>REFLECT<b>IQ</b></h1><div class="sub">SHARD BEACON &middot; LED CONTROL</div>
<div class="card"><div class="lbl">Warning pattern</div><div class="g" id="modes"></div></div>
<div class="card"><div class="lbl">Colour</div>
 <div class="row">Main <input type="color" id="c1"><span style="flex:1"></span>Second <input type="color" id="c2"></div>
 <div class="sw" id="sw"></div></div>
<div class="card"><div class="lbl">Brightness &amp; speed</div>
 <div class="row">Bright <input type="range" id="b" min="5" max="255"><span class="v" id="bv"></span></div>
 <div class="row">Speed <input type="range" id="s" min="1" max="10"><span class="v" id="sv"></span></div></div>
<div class="card"><div class="lbl">Light sensor</div>
 <div class="row"><button id="au" style="flex:1">AUTO: OFF</button></div>
 <div class="row">Light now <span style="flex:1"></span><span class="v" id="lv">-</span></div>
 <div class="row">Dark below <input type="range" id="d" min="100" max="2500" step="50"><span class="v" id="dv"></span></div></div>
</div><script>
const M=["Solid","Strobe","Double flash","Beacon spin","Alternate","Breathe","Chase","SOS","Hazard","Off"];
const P=["#ffc800","#ff8c00","#ff0000","#0050ff","#ffffff","#00ff40","#ff00c8"];
let st={m:0,c1:"#ffc800",c2:"#ff0000",b:255,s:5,a:0,d:700,l:0,k:0};const $=i=>document.getElementById(i);
function send(){fetch(`/set?m=${st.m}&c1=${st.c1.slice(1)}&c2=${st.c2.slice(1)}&b=${st.b}&s=${st.s}&a=${st.a}&d=${st.d}`)}
let tm;function later(){clearTimeout(tm);tm=setTimeout(send,120)}
function draw(){[...$("modes").children].forEach((e,i)=>e.className=i==st.m?"on":"");
 $("c1").value=st.c1;$("c2").value=st.c2;$("b").value=st.b;$("s").value=st.s;$("d").value=st.d;
 $("bv").textContent=Math.round(st.b/2.55)+"%";$("sv").textContent=st.s;$("dv").textContent=st.d+"mV";
 $("au").textContent="AUTO: "+(st.a?"ON":"OFF");$("au").className=st.a?"on":"";
 $("lv").textContent=st.l+"mV"+(st.k?" (dark)":"")}
M.forEach((n,i)=>{const b=document.createElement("button");b.textContent=n;b.onclick=()=>{st.m=i;draw();send()};$("modes").appendChild(b)});
P.forEach(c=>{const e=document.createElement("i");e.style.background=c;e.onclick=()=>{st.c1=c;draw();send()};$("sw").appendChild(e)});
$("c1").oninput=e=>{st.c1=e.target.value;later()};$("c2").oninput=e=>{st.c2=e.target.value;later()};
$("b").oninput=e=>{st.b=+e.target.value;draw();later()};$("s").oninput=e=>{st.s=+e.target.value;draw();later()};
$("d").oninput=e=>{st.d=+e.target.value;draw();later()};$("au").onclick=()=>{st.a=st.a?0:1;draw();send()};
function poll(){fetch("/state").then(r=>r.json()).then(j=>{st.l=j.l;st.k=j.k;draw()}).catch(()=>{})}
fetch("/state").then(r=>r.json()).then(j=>{st=j;draw();setInterval(poll,1000)}).catch(draw);
</script></body></html>
)rawliteral";

uint32_t dim(uint32_t c, float k) { return ring.Color(((c >> 16) & 0xFF) * k, ((c >> 8) & 0xFF) * k, (c & 0xFF) * k); }
void fillAll(uint32_t c) { for (int i = 0; i < NUM_LEDS; i++) ring.setPixelColor(i, c); }

String stateJson() {
  char b[160];
  snprintf(b, sizeof(b), "{\"m\":%u,\"c1\":\"#%06lx\",\"c2\":\"#%06lx\",\"b\":%u,\"s\":%u,\"a\":%u,\"d\":%u,\"l\":%d,\"k\":%u}",
           mode, (unsigned long)col1, (unsigned long)col2, bright, speed, autoMode, darkMv, ldrMv, isDark);
  return String(b);
}

const char SOS[] = "10101" "000" "11101110111" "000" "10101" "0000000";

void render() {
  unsigned long t = millis();
  float k = 2.2f - speed * 0.2f;
  ring.clear();
  if (!autoMode || isDark) switch (mode) {
    case 0: fillAll(col1); break;
    case 1: if (t % (unsigned long)(500 * k + 80) < 60) fillAll(col1); break;
    case 2: { unsigned long x = t % (unsigned long)(1000 * k + 300); if (x < 60 || (x >= 150 && x < 210)) fillAll(col1); } break;
    case 3: { float pos = fmodf(t / (60.0f * k), NUM_LEDS);
              for (int i = 0; i < NUM_LEDS; i++) { float d = fabsf(i - pos); d = min(d, (float)NUM_LEDS - d);
                float l = 1.0f - d / 3.0f; if (l > 0) ring.setPixelColor(i, dim(col1, l * l)); } } break;
    case 4: { bool ph = (t / (unsigned long)(400 * k)) % 2;
              for (int i = 0; i < NUM_LEDS; i++) ring.setPixelColor(i, ((i < NUM_LEDS / 2) ^ ph) ? col1 : col2); } break;
    case 5: { float s = (sinf(t / (400.0f * k)) + 1) / 2; fillAll(dim(col1, 0.04f + 0.96f * s * s)); } break;
    case 6: { int off = (t / (unsigned long)(90 * k)) % 3;
              for (int i = 0; i < NUM_LEDS; i++) if ((i + off) % 3 == 0) ring.setPixelColor(i, col1); } break;
    case 7: { unsigned long unit = 150 * k + 40; if (SOS[(t / unit) % (sizeof(SOS) - 1)] == '1') fillAll(col1); } break;
    case 8: if ((t / (unsigned long)(500 * k)) % 2 == 0) fillAll(col1); break;
    default: break;
  }
  ring.setBrightness(bright);
  ring.show();
}

// ---------- user LED (GPIO7) ----------
// Program this the way you like. Examples:  userLed(true);  or  analogWrite(PIN_LED, 40);  for a dim glow.
void userLed(bool on) { digitalWrite(PIN_LED, on ? HIGH : LOW); }
void userLedLoop() {
  // Default behaviour: short blink every 3 s so you know the beacon is alive. Replace with your own logic.
  userLed((millis() % 3000) < 60);
}

void handleSet() {
  if (server.hasArg("m"))  mode   = constrain(server.arg("m").toInt(), 0, 9);
  if (server.hasArg("b"))  bright = constrain(server.arg("b").toInt(), 0, 255);
  if (server.hasArg("s"))  speed  = constrain(server.arg("s").toInt(), 1, 10);
  if (server.hasArg("c1")) col1   = strtoul(server.arg("c1").c_str(), nullptr, 16) & 0xFFFFFF;
  if (server.hasArg("c2")) col2   = strtoul(server.arg("c2").c_str(), nullptr, 16) & 0xFFFFFF;
  if (server.hasArg("a"))  autoMode = server.arg("a").toInt() != 0;
  if (server.hasArg("d"))  darkMv = constrain(server.arg("d").toInt(), 50, 3000);
  dirty = true; lastChange = millis();
  server.send(200, "application/json", stateJson());
}
void redirectHome() { server.sendHeader("Location", "http://192.168.4.1/", true); server.send(302, "text/plain", ""); }

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  pinMode(PIN_LED, OUTPUT); userLed(false);
  ring.begin(); ring.clear(); ring.show();
  prefs.begin("riq", false);
  mode = prefs.getUChar("m", mode); bright = prefs.getUChar("b", bright); speed = prefs.getUChar("s", speed);
  col1 = prefs.getULong("c1", col1); col2 = prefs.getULong("c2", col2);
  autoMode = prefs.getBool("a", autoMode); darkMv = prefs.getUShort("d", darkMv);

  WiFi.mode(WIFI_AP);
  WiFi.softAPConfig(IPAddress(192, 168, 4, 1), IPAddress(192, 168, 4, 1), IPAddress(255, 255, 255, 0));
  WiFi.softAP(AP_SSID, AP_PASS);
  WiFi.setTxPower(WIFI_POWER_8_5dBm);       // the Super Mini's small antenna is more stable at lower power
  dns.start(53, "*", WiFi.softAPIP());
  server.on("/", [] { server.send_P(200, "text/html", PAGE); });
  server.on("/set", handleSet);
  server.on("/state", [] { server.send(200, "application/json", stateJson()); });
  server.onNotFound(redirectHome);
  server.begin();
}

void loop() {
  dns.processNextRequest();
  server.handleClient();
  static unsigned long lastLdr = 0, lastFrame = 0;
  if (millis() - lastLdr > 250) {           // LDR with hysteresis: dark below darkMv, light again above darkMv + 300
    lastLdr = millis();
    long s = 0; for (int i = 0; i < 8; i++) s += analogReadMilliVolts(PIN_LDR);
    ldrMv = s / 8;
    if (!isDark && ldrMv < darkMv) isDark = true;
    if (isDark && ldrMv > darkMv + 300) isDark = false;
  }
  if (millis() - lastFrame >= 20) { lastFrame = millis(); render(); }
  userLedLoop();
  if (dirty && millis() - lastChange > 2000) {
    prefs.putUChar("m", mode); prefs.putUChar("b", bright); prefs.putUChar("s", speed);
    prefs.putULong("c1", col1); prefs.putULong("c2", col2); prefs.putBool("a", autoMode); prefs.putUShort("d", darkMv);
    dirty = false;
  }
}
