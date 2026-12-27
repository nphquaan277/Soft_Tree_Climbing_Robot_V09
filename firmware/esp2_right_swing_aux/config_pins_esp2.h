#pragma once
/**
 * config_pins_esp2.h — Phan chan ESP32-S3 Super Mini #2 (BOARD PHAI +X)
 * Quan ly:
 *   - 4 dong co xoay goc chan (GA12-1..4 SWING: FL, FR, RL, RR) qua DRV8833 #3 & #4
 *   - 4 kenh Encoder C1 (FL, FR, RL, RR)
 *   - Dong co Rung N20 (3-6V) qua DRV8833 #5 Kenh A (cap nguon 5V_REG!)
 *   - Van khi nen / Bom mini 5V qua DRV8833 #5 Kenh B (cap nguon 5V_REG!)
 *
 * AN TOAN STRAPPING & USB:
 *   - KHONG DUNG GPIO0, GPIO19, GPIO20, GPIO43, GPIO45, GPIO46, GPIO48.
 *   - DRV8833 #3, #4, #5 co nSLEEP (EEP) keo len 3.3V qua tro 10k.
 */

#define ESP2_NODE_ROLE        "ESP2_SWING"

// 4 Kenh PWM cho DRV8833 #3 (Swing FL, Swing FR)
#define PIN_SWING_FL_IN1      4
#define PIN_SWING_FL_IN2      5
#define PIN_SWING_FR_IN1      6
#define PIN_SWING_FR_IN2      7

// 4 Kenh PWM cho DRV8833 #4 (Swing RL, Swing RR)
#define PIN_SWING_RL_IN1      8
#define PIN_SWING_RL_IN2      9
#define PIN_SWING_RR_IN1      10
#define PIN_SWING_RR_IN2      11

// 4 Kenh Encoder C1 (Chi cap nguon 3.3V tu ESP2!)
#define PIN_ENC_SWING_FL      1
#define PIN_ENC_SWING_FR      12
#define PIN_ENC_SWING_RL      13
#define PIN_ENC_SWING_RR      44

// Phu tai 5V tren DRV8833 #5 (VCC=5V_REG, IN2 & IN4 noi GND cung)
#define PIN_N20_VIB_PWM       2   // DRV5 IN1 -> OUT1/2: Motor rung N20
#define PIN_VALVE_5V_PWM      3   // DRV5 IN3 (+10k GND) -> OUT3/4: Van khi 5V

#define SWING_MAX_ABS_TICKS   120L
