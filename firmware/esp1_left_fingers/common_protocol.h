#pragma once
/**
 * common_protocol.h — Giao thuc JSON WebSocket chung cho Robot Leo Cay V09
 * Hai board ESP32-S3 Super Mini tu dong lay dia chi MAC WiFi that (AA:BB:CC:DD:EE:FF)
 * va dang ky len Python FastAPI Server (/ws) de dieu khien tu Web (FastAPI / GitHub Pages).
 */

#define V09_FW_VERSION        "V09.2.0-FASTAPI-MAC"
#define V09_DEFAULT_WIFI_SSID "YOUR_WIFI_SSID"
#define V09_DEFAULT_WIFI_PASS "YOUR_WIFI_PASSWORD"
#define V09_DEFAULT_WS_HOST   "v09-climbing-robot-fastapi.onrender.com"
#define V09_DEFAULT_WS_PORT   443
#define V09_DEFAULT_WS_USE_SSL true
#define V09_DEFAULT_WS_PATH   "/ws"

// An toan dong co & pin LiHV 2S (Coddar 850mAh)
#define V09_PWM_FREQ_HZ       15000
#define V09_PWM_RES_BITS      10
#define V09_PWM_MAX_RAW       1023
#define V09_MAX_MOTOR_VOLT    6.0f    // Gioi han dien ap RMS dat len GA12-N20 6V khi DRV1..4 cap 2S 8.4V
#define V09_VBAT_CRITICAL_V   6.60f   // Tu dong cat motor khi pin 2S sut duoi 6.60V (bao ve cell)
#define V09_WATCHDOG_MS       3000UL  // Mat lenh PWM giu tay > 3s -> tu dong dung khan cap
#define V09_TELEMETRY_MS      400UL   // Chu ky gui telemetry len server (ms)
#define V09_PING_MS           15000UL // Chu ky WebSocket keepalive heartbeat

/**
 * Tinh gioi han duty toi da (0..1023) de dien ap hieu dung tren motor khong vuot qua 6.0V
 * khi nguon cap cho DRV8833 la pin 2S (vbat ~ 6.6 - 8.7V).
 */
inline int v09_compute_duty_limit(float vbat) {
  if (vbat < 6.0f) vbat = 8.4f;
  float ratio = V09_MAX_MOTOR_VOLT / vbat;
  if (ratio > 1.0f) ratio = 1.0f;
  if (ratio < 0.45f) ratio = 0.45f;
  return (int)(ratio * V09_PWM_MAX_RAW);
}
