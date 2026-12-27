#pragma once
/**
 * config_pins_esp1.h — Phan chan ESP32-S3 Super Mini #1 (BOARD TRAI -X)
 * Quan ly:
 *   - 4 dong co gap/duoi ngon (GA12-5..8 FOLD: FL, FR, RL, RR) qua DRV8833 #1 & #2
 *   - 4 kenh Encoder C1 (FL, FR, RL, RR)
 *   - Do dien ap pin 2S (ADC1_CH0 tren GPIO1 qua cau chia ap 100k / 33k)
 *   - Chan nSLEEP chung cho DRV1 & DRV2 (GPIO3, keo xuong GND bang tro 10k)
 *
 * AN TOAN STRAPPING & USB:
 *   - KHONG DUNG GPIO0, GPIO19, GPIO20, GPIO43, GPIO45, GPIO46, GPIO48.
 *   - GPIO44 (U0RXD) la chan INPUT cho Encoder Fold RR -> an toan khi boot.
 */

#define ESP1_NODE_ROLE        "ESP1_FINGERS"

// Cau chia ap do pin 2S: VBAT_SW --[100k]--+--[33k]-- GND
#define PIN_VBAT_ADC          1
#define VBAT_DIVIDER_RATIO    4.0303f

// Chan cho phep DRV8833 #1 & #2
#define PIN_NSLEEP_DRV12      3

// 4 Kenh PWM cho DRV8833 #1 (Fold FL, Fold FR)
#define PIN_FOLD_FL_IN1       4
#define PIN_FOLD_FL_IN2       5
#define PIN_FOLD_FR_IN1       6
#define PIN_FOLD_FR_IN2       7

// 4 Kenh PWM cho DRV8833 #2 (Fold RL, Fold RR)
#define PIN_FOLD_RL_IN1       8
#define PIN_FOLD_RL_IN2       9
#define PIN_FOLD_RR_IN1       10
#define PIN_FOLD_RR_IN2       11

// 4 Kenh Encoder C1 (CHi cap nguon 3.3V tu ESP1!)
#define PIN_ENC_FOLD_FL       2
#define PIN_ENC_FOLD_FR       12
#define PIN_ENC_FOLD_RL       13
#define PIN_ENC_FOLD_RR       44

#define FOLD_GRIP_TICKS_DEFAULT   180L
#define FOLD_RELEASE_TICKS        0L
