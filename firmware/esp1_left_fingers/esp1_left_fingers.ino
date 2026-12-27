/**
 * esp1_left_fingers.ino — Firmware ESP32-S3 Super Mini #1 (BOARD TRAI -X)
 * Soft Tree Climbing Robot V09 — Ket noi Python FastAPI (/ws) theo dia chi MAC that
 *
 * Thu vien can cai trong Arduino IDE Library Manager:
 *  - WebSockets by Markus Sattler (Links2004) >= 2.4.1
 *  - ArduinoJson by Benoit Blanchon >= 7.0.0
 *
 * Board Arduino IDE: ESP32S3 Dev Module | USB CDC On Boot: Enabled
 * Lenh Serial Monitor (115200 baud):
 *   WIFI <ssid> <pass>          -> Luu WiFi vao NVS va khoi dong lai
 *   WS <host> <port> <path> <ssl 0|1>  -> VD LAN: WS 192.168.1.50 8000 /ws 0
 *   MAC | STATUS | ZERO | INV <0..3> | STOP
 */

#include <Arduino.h>
#include <WiFi.h>
#include <Preferences.h>
#include <WebSocketsClient.h>
#include <ArduinoJson.h>

#include "common_protocol.h"
#include "config_pins_esp1.h"

Preferences prefs;
WebSocketsClient webSocket;

String cfgSsid   = V09_DEFAULT_WIFI_SSID;
String cfgPass   = V09_DEFAULT_WIFI_PASS;
String cfgHost   = V09_DEFAULT_WS_HOST;
uint16_t cfgPort = V09_DEFAULT_WS_PORT;
String cfgPath   = V09_DEFAULT_WS_PATH;
bool cfgSsl      = V09_DEFAULT_WS_USE_SSL;
String myMac     = "";

const int PIN_IN1[4] = { PIN_FOLD_FL_IN1, PIN_FOLD_FR_IN1, PIN_FOLD_RL_IN1, PIN_FOLD_RR_IN1 };
const int PIN_IN2[4] = { PIN_FOLD_FL_IN2, PIN_FOLD_FR_IN2, PIN_FOLD_RL_IN2, PIN_FOLD_RR_IN2 };
const int PIN_ENC[4] = { PIN_ENC_FOLD_FL, PIN_ENC_FOLD_FR, PIN_ENC_FOLD_RL, PIN_ENC_FOLD_RR };

volatile long encTicks[4]   = { 0, 0, 0, 0 };
volatile int8_t encDir[4]   = { 1, 1, 1, 1 };
int8_t motorInvert[4]       = { 1, 1, 1, 1 };

enum DriveMode : uint8_t { MODE_STOP = 0, MODE_PWM = 1, MODE_TARGET = 2 };
DriveMode chMode[4]         = { MODE_STOP, MODE_STOP, MODE_STOP, MODE_STOP };
int chPwmPct[4]             = { 0, 0, 0, 0 };
long chTargetTicks[4]       = { 0, 0, 0, 0 };
int chTargetSpeed[4]        = { 75, 75, 75, 75 };
uint32_t chTargetStartMs[4] = { 0, 0, 0, 0 };

float vbatFiltered          = 8.20f;
bool criticalCutoff         = false;
bool wsConnected            = false;
uint32_t lastCmdMs          = 0;
uint32_t lastTelemetryMs    = 0;
uint32_t lastSampleMs       = 0;

void IRAM_ATTR isrEnc0() { encTicks[0] += encDir[0]; }
void IRAM_ATTR isrEnc1() { encTicks[1] += encDir[1]; }
void IRAM_ATTR isrEnc2() { encTicks[2] += encDir[2]; }
void IRAM_ATTR isrEnc3() { encTicks[3] += encDir[3]; }

void applyMotorRaw(uint8_t ch, int signedPct) {
  if (ch >= 4) return;
  if (criticalCutoff) signedPct = 0;
  signedPct = constrain(signedPct, -100, 100);
  int eff = signedPct * motorInvert[ch];

  if (eff > 0) encDir[ch] = 1;
  else if (eff < 0) encDir[ch] = -1;

  int maxDuty = v09_compute_duty_limit(vbatFiltered);
  uint32_t duty = (uint32_t)((abs(eff) / 100.0f) * maxDuty);

  if (eff > 0) {
    ledcWrite(PIN_IN1[ch], duty);
    ledcWrite(PIN_IN2[ch], 0);
  } else if (eff < 0) {
    ledcWrite(PIN_IN1[ch], 0);
    ledcWrite(PIN_IN2[ch], duty);
  } else {
    ledcWrite(PIN_IN1[ch], 0);
    ledcWrite(PIN_IN2[ch], 0);
  }
}

void emergencyStopAll(const char* reason) {
  for (uint8_t i = 0; i < 4; i++) {
    chMode[i] = MODE_STOP;
    chPwmPct[i] = 0;
    applyMotorRaw(i, 0);
  }
  if (reason && strlen(reason) > 0) {
    Serial.printf("[E-STOP] %s\n", reason);
  }
}

void sendRegistration() {
  JsonDocument doc;
  doc["type"] = "register";
  doc["mac"] = myMac;
  doc["role"] = ESP1_NODE_ROLE;
  doc["fw"] = V09_FW_VERSION;
  doc["channels"] = 4;
  String out;
  serializeJson(doc, out);
  webSocket.sendTXT(out);
  Serial.printf("[WS] Registered MAC=%s role=%s\n", myMac.c_str(), ESP1_NODE_ROLE);
}

void sendTelemetry() {
  if (!wsConnected) return;
  JsonDocument doc;
  doc["type"] = "telemetry";
  doc["mac"] = myMac;
  doc["role"] = ESP1_NODE_ROLE;
  doc["vbat"] = roundf(vbatFiltered * 100.0f) / 100.0f;
  doc["cutoff"] = criticalCutoff;
  doc["rssi"] = WiFi.RSSI();
  doc["uptimeMs"] = millis();

  JsonArray enc = doc["enc"].to<JsonArray>();
  JsonArray pwm = doc["pwm"].to<JsonArray>();
  JsonArray inv = doc["inv"].to<JsonArray>();
  noInterrupts();
  long snap[4] = { encTicks[0], encTicks[1], encTicks[2], encTicks[3] };
  interrupts();
  for (int i = 0; i < 4; i++) {
    enc.add(snap[i]);
    pwm.add(chPwmPct[i]);
    inv.add(motorInvert[i]);
  }
  String out;
  serializeJson(doc, out);
  webSocket.sendTXT(out);
}

void setPairTarget(int idx0, int idx1, long tgt, int spd) {
  int idxs[2] = { idx0, idx1 };
  uint32_t now = millis();
  for (int k = 0; k < 2; k++) {
    int i = idxs[k];
    chMode[i] = MODE_TARGET;
    chTargetTicks[i] = tgt;
    chTargetSpeed[i] = constrain(abs(spd), 25, 100);
    chTargetStartMs[i] = now;
  }
}

void handleCommand(const String& payload) {
  JsonDocument doc;
  DeserializationError err = deserializeJson(doc, payload);
  if (err) {
    Serial.printf("[WS] JSON err: %s\n", err.c_str());
    return;
  }

  const char* type = doc["type"] | "";
  if (strcmp(type, "registered") == 0 || strcmp(type, "pong") == 0) {
    return;
  }

  const char* cmd = doc["cmd"] | "";
  if (strlen(cmd) == 0) return;
  lastCmdMs = millis();

  if (strcmp(cmd, "ESTOP") == 0 || strcmp(cmd, "STOP") == 0) {
    emergencyStopAll("Remote E-STOP");
    sendTelemetry();
    return;
  }
  if (strcmp(cmd, "PING") == 0) {
    sendTelemetry();
    return;
  }
  if (strcmp(cmd, "ZERO") == 0) {
    noInterrupts();
    for (int i = 0; i < 4; i++) encTicks[i] = 0;
    interrupts();
    sendTelemetry();
    return;
  }
  if (strcmp(cmd, "INVERT") == 0) {
    int ch = doc["ch"] | -1;
    if (ch >= 0 && ch < 4) {
      motorInvert[ch] = (motorInvert[ch] == 1) ? -1 : 1;
      prefs.begin("v09_esp1", false);
      String key = "inv" + String(ch);
      prefs.putChar(key.c_str(), motorInvert[ch]);
      prefs.end();
      sendTelemetry();
    }
    return;
  }
  if (strcmp(cmd, "MOTOR_PWM") == 0 || strcmp(cmd, "MOTOR") == 0) {
    int ch = doc["ch"] | -1;
    int speed = doc["speed"] | 0;
    if (ch >= 0 && ch < 4) {
      chMode[ch] = (speed == 0) ? MODE_STOP : MODE_PWM;
      chPwmPct[ch] = constrain(speed, -100, 100);
      applyMotorRaw(ch, chPwmPct[ch]);
    }
    return;
  }
  if (strcmp(cmd, "MOVE_TICKS") == 0) {
    int ch = doc["ch"] | -1;
    long tgt = doc["ticks"] | 0L;
    int spd = abs((int)(doc["speed"] | 75));
    if (ch >= 0 && ch < 4) {
      chMode[ch] = MODE_TARGET;
      chTargetTicks[ch] = tgt;
      chTargetSpeed[ch] = constrain(spd, 25, 100);
      chTargetStartMs[ch] = millis();
    }
    return;
  }
  if (strcmp(cmd, "GRIP_PAIR") == 0) {
    const char* pair = doc["pair"] | "front";
    long tgt = doc["ticks"] | FOLD_GRIP_TICKS_DEFAULT;
    int spd = abs((int)(doc["speed"] | 75));
    if (strcmp(pair, "rear") == 0) setPairTarget(2, 3, tgt, spd);
    else setPairTarget(0, 1, tgt, spd);
    return;
  }
  if (strcmp(cmd, "GRIP_ALL") == 0) {
    long tgt = doc["ticks"] | FOLD_GRIP_TICKS_DEFAULT;
    int spd = abs((int)(doc["speed"] | 75));
    setPairTarget(0, 1, tgt, spd);
    setPairTarget(2, 3, tgt, spd);
    return;
  }
  if (strcmp(cmd, "RELEASE_ALL") == 0) {
    long tgt = doc["ticks"] | FOLD_RELEASE_TICKS;
    int spd = abs((int)(doc["speed"] | 75));
    setPairTarget(0, 1, tgt, spd);
    setPairTarget(2, 3, tgt, spd);
    return;
  }
}

void onWsEvent(WStype_t type, uint8_t* payload, size_t length) {
  switch (type) {
    case WStype_DISCONNECTED:
      wsConnected = false;
      emergencyStopAll("WebSocket disconnected");
      break;
    case WStype_CONNECTED:
      wsConnected = true;
      lastCmdMs = millis();
      sendRegistration();
      sendTelemetry();
      break;
    case WStype_TEXT:
      handleCommand(String((char*)payload, length));
      break;
    default:
      break;
  }
}

void loadConfig() {
  prefs.begin("v09_esp1", false);
  cfgSsid = prefs.getString("ssid", V09_DEFAULT_WIFI_SSID);
  cfgPass = prefs.getString("pass", V09_DEFAULT_WIFI_PASS);
  cfgHost = prefs.getString("host", V09_DEFAULT_WS_HOST);
  cfgPort = prefs.getUShort("port", V09_DEFAULT_WS_PORT);
  cfgPath = prefs.getString("path", V09_DEFAULT_WS_PATH);
  cfgSsl  = prefs.getBool("ssl", V09_DEFAULT_WS_USE_SSL);
  for (int i = 0; i < 4; i++) {
    String key = "inv" + String(i);
    int8_t v = prefs.getChar(key.c_str(), 1);
    motorInvert[i] = (v == -1) ? -1 : 1;
  }
  prefs.end();
}

void handleSerialCli() {
  if (!Serial.available()) return;
  String line = Serial.readStringUntil('\n');
  line.trim();
  if (line.length() == 0) return;

  if (line.equalsIgnoreCase("MAC")) {
    Serial.printf("ESP1 MAC ADDRESS = %s (role=%s)\n", myMac.c_str(), ESP1_NODE_ROLE);
  } else if (line.equalsIgnoreCase("STATUS")) {
    Serial.printf("WiFi=%d WS=%d Host=%s://%s:%u%s VBAT=%.2fV Enc=[%ld,%ld,%ld,%ld]\n",
                  WiFi.status() == WL_CONNECTED, wsConnected,
                  cfgSsl ? "wss" : "ws", cfgHost.c_str(), cfgPort, cfgPath.c_str(),
                  vbatFiltered, encTicks[0], encTicks[1], encTicks[2], encTicks[3]);
  } else if (line.equalsIgnoreCase("STOP")) {
    emergencyStopAll("Serial STOP");
  } else if (line.equalsIgnoreCase("ZERO")) {
    noInterrupts();
    for (int i = 0; i < 4; i++) encTicks[i] = 0;
    interrupts();
    Serial.println("Encoders zeroed.");
  } else if (line.startsWith("INV ")) {
    int ch = line.substring(4).toInt();
    if (ch >= 0 && ch < 4) {
      motorInvert[ch] = (motorInvert[ch] == 1) ? -1 : 1;
      prefs.begin("v09_esp1", false);
      String key = "inv" + String(ch);
      prefs.putChar(key.c_str(), motorInvert[ch]);
      prefs.end();
      Serial.printf("CH%d invert=%d\n", ch, motorInvert[ch]);
    }
  } else if (line.startsWith("WIFI ")) {
    int sp = line.indexOf(' ', 5);
    if (sp > 5) {
      cfgSsid = line.substring(5, sp);
      cfgPass = line.substring(sp + 1);
      prefs.begin("v09_esp1", false);
      prefs.putString("ssid", cfgSsid);
      prefs.putString("pass", cfgPass);
      prefs.end();
      Serial.printf("Saved WiFi SSID=%s. Rebooting...\n", cfgSsid.c_str());
      delay(300);
      ESP.restart();
    }
  } else if (line.startsWith("WS ")) {
    int p1 = line.indexOf(' ', 3);
    int p2 = (p1 > 0) ? line.indexOf(' ', p1 + 1) : -1;
    int p3 = (p2 > 0) ? line.indexOf(' ', p2 + 1) : -1;
    if (p1 > 3 && p2 > p1) {
      cfgHost = line.substring(3, p1);
      cfgPort = (uint16_t)line.substring(p1 + 1, p2).toInt();
      cfgPath = (p3 > p2) ? line.substring(p2 + 1, p3) : line.substring(p2 + 1);
      cfgSsl  = (p3 > p2) ? (line.substring(p3 + 1).toInt() != 0) : false;
      prefs.begin("v09_esp1", false);
      prefs.putString("host", cfgHost);
      prefs.putUShort("port", cfgPort);
      prefs.putString("path", cfgPath);
      prefs.putBool("ssl", cfgSsl);
      prefs.end();
      Serial.printf("Saved WS %s://%s:%u%s. Rebooting...\n", cfgSsl ? "wss" : "ws", cfgHost.c_str(), cfgPort, cfgPath.c_str());
      delay(300);
      ESP.restart();
    }
  }
}

void setup() {
  Serial.begin(115200);
  delay(400);
  loadConfig();

  pinMode(PIN_NSLEEP_DRV12, OUTPUT);
  digitalWrite(PIN_NSLEEP_DRV12, HIGH);

  for (int i = 0; i < 4; i++) {
    ledcAttach(PIN_IN1[i], V09_PWM_FREQ_HZ, V09_PWM_RES_BITS);
    ledcAttach(PIN_IN2[i], V09_PWM_FREQ_HZ, V09_PWM_RES_BITS);
    ledcWrite(PIN_IN1[i], 0);
    ledcWrite(PIN_IN2[i], 0);
    pinMode(PIN_ENC[i], INPUT_PULLUP);
  }
  attachInterrupt(digitalPinToInterrupt(PIN_ENC[0]), isrEnc0, RISING);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC[1]), isrEnc1, RISING);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC[2]), isrEnc2, RISING);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC[3]), isrEnc3, RISING);

  analogReadResolution(12);
  analogSetPinAttenuation(PIN_VBAT_ADC, ADC_11db);

  WiFi.mode(WIFI_STA);
  myMac = WiFi.macAddress();
  myMac.toUpperCase();

  Serial.println("\n================================================");
  Serial.printf(" V09 BOARD TRAI (%s | %s)\n", ESP1_NODE_ROLE, V09_FW_VERSION);
  Serial.printf(" DIA CHI MAC THAT: %s\n", myMac.c_str());
  Serial.println("================================================");

  WiFi.begin(cfgSsid.c_str(), cfgPass.c_str());
  uint32_t t0 = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - t0 < 12000) {
    delay(250);
    Serial.print(".");
  }
  if (WiFi.status() == WL_CONNECTED) {
    Serial.printf("\nWiFi OK! IP=%s\n", WiFi.localIP().toString().c_str());
  } else {
    Serial.println("\nWiFi chua ket noi! Go: WIFI <ssid> <pass>");
  }

  if (cfgSsl) {
    webSocket.beginSSL(cfgHost.c_str(), cfgPort, cfgPath.c_str());
  } else {
    webSocket.begin(cfgHost.c_str(), cfgPort, cfgPath.c_str());
  }
  webSocket.onEvent(onWsEvent);
  webSocket.setReconnectInterval(3000);
  webSocket.enableHeartbeat(V09_PING_MS, 3000, 2);
}

void loop() {
  handleSerialCli();
  webSocket.loop();

  uint32_t now = millis();

  if (now - lastSampleMs >= 20) {
    lastSampleMs = now;
    uint32_t mv = analogReadMilliVolts(PIN_VBAT_ADC);
    float instV = (mv * VBAT_DIVIDER_RATIO) / 1000.0f;
    if (instV > 4.0f) {
      vbatFiltered = 0.85f * vbatFiltered + 0.15f * instV;
    } else {
      vbatFiltered = 0.90f * vbatFiltered + 0.10f * instV;
    }

    if (instV > 4.5f && vbatFiltered < V09_VBAT_CRITICAL_V) {
      if (!criticalCutoff) {
        criticalCutoff = true;
        emergencyStopAll("Low VBAT < 6.60V");
      }
    } else if (vbatFiltered > 7.00f) {
      criticalCutoff = false;
    }

    if (now - lastCmdMs > V09_WATCHDOG_MS) {
      for (int i = 0; i < 4; i++) {
        if (chMode[i] == MODE_PWM && chPwmPct[i] != 0) {
          chMode[i] = MODE_STOP;
          chPwmPct[i] = 0;
          applyMotorRaw(i, 0);
        }
      }
    }

    noInterrupts();
    long cur[4] = { encTicks[0], encTicks[1], encTicks[2], encTicks[3] };
    interrupts();

    for (int i = 0; i < 4; i++) {
      if (chMode[i] == MODE_TARGET) {
        long err = chTargetTicks[i] - cur[i];
        if (abs(err) <= 3 || (now - chTargetStartMs[i] > 2800)) {
          chMode[i] = MODE_STOP;
          chPwmPct[i] = 0;
          applyMotorRaw(i, 0);
        } else {
          int mag = (abs(err) < 25) ? max(38, chTargetSpeed[i] / 2) : chTargetSpeed[i];
          int cmdSpd = (err > 0) ? mag : -mag;
          chPwmPct[i] = cmdSpd;
          applyMotorRaw(i, cmdSpd);
        }
      }
    }
  }

  if (now - lastTelemetryMs >= V09_TELEMETRY_MS) {
    lastTelemetryMs = now;
    sendTelemetry();
  }
}
