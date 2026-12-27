#pragma once
/**
 * common_protocol.h — Giao thuc JSON WebSocket chung cho Robot Leo Cay V09
 * Ban sao dong bo trong thu muc sketch ESP2 de Arduino IDE compile doc lap 100%.
 */

#define V09_FW_VERSION        "V09.2.0-FASTAPI-MAC"
#define V09_DEFAULT_WIFI_SSID "YOUR_WIFI_SSID"
#define V09_DEFAULT_WIFI_PASS "YOUR_WIFI_PASSWORD"
#define V09_DEFAULT_WS_HOST   "v09-climbing-robot-fastapi.onrender.com"
#define V09_DEFAULT_WS_PORT   443
#define V09_DEFAULT_WS_USE_SSL true
#define V09_DEFAULT_WS_PATH   "/ws"

#define V09_PWM_FREQ_HZ       15000
#define V09_PWM_RES_BITS      10
#define V09_PWM_MAX_RAW       1023
#define V09_MAX_MOTOR_VOLT    6.0f
#define V09_VBAT_CRITICAL_V   6.60f
#define V09_WATCHDOG_MS       3000UL
#define V09_TELEMETRY_MS      400UL
#define V09_PING_MS           15000UL

inline int v09_compute_duty_limit(float vbat) {
  if (vbat < 6.0f) vbat = 8.4f;
  float ratio = V09_MAX_MOTOR_VOLT / vbat;
  if (ratio > 1.0f) ratio = 1.0f;
  if (ratio < 0.45f) ratio = 0.45f;
  return (int)(ratio * V09_PWM_MAX_RAW);
}
