# Sơ Đồ Đi Dây, Bản Đồ Hàn Perfboard 5×7 cm & Sơ Đồ Chân Từng Cụm — Robot Leo Cây V09

Ba sơ đồ độ phân giải cao đi kèm:
1. [01_So_Do_Di_Day_Tong_The_V09.png](./diagrams/01_So_Do_Di_Day_Tong_The_V09.png) — Đi dây tổng thể 3 tầng + Domino KF128 (2.54 mm)
2. [02_Ban_Do_Han_Perfboard_5x7_V09.png](./diagrams/02_Ban_Do_Han_Perfboard_5x7_V09.png) — Bản đồ hàn Perfboard 5×7 cm (Mặt trên & Mặt đáy lật gương)
3. [03_So_Do_Chan_Tung_Cum_V09.png](./diagrams/03_So_Do_Chan_Tung_Cum_V09.png) — Sơ đồ chân chi tiết từng cụm độc lập

---

## Cụm 1 — Nguồn Pin Coddar 2S, BMS HW-391, Công Tắc MTS-102 & Hạ Áp Mini-560 (5V)

| Sợi / Điểm nối | Từ chân | Tới chân | Dây (AWG & Màu) | Ghi chú |
| :--- | :--- | :--- | :--- | :--- |
| **W01** | Pin Coddar `XT30 (+)` | `HW-391` pad **B+** | 18 AWG Đỏ | Dòng cao 20A |
| **W02** | Pin Coddar `XT30 (−)` | `HW-391` pad **B−** | 18 AWG Đen | Cực âm gốc |
| **W03** | Pin `JST-XH 3P` dây giữa | `HW-391` pad **BM** | 24 AWG Trắng | Điểm cân bằng 2 cell (~4.2V) |
| **W04** | `HW-391` pad **P+** | `MTS-102` chân giữa (Pin 2) | 18 AWG Đỏ | Đóng/ngắt nguồn tổng |
| **W05** | `MTS-102` chân ON (Pin 3) | Board Trái `J_PWR` Pin 1 (`VM_2S`) | 18 AWG Đỏ | Nguồn sau công tắc 7.4–8.7V |
| **W06** | `HW-391` pad **P−** | Board Trái `J_PWR` Pin 2 (`GND`) | 18 AWG Đen | Điểm GND sao hệ thống |
| **W07** | `Mini-560 OUT+ (Q4)` | Rail `5V_REG` + Tụ `220µF 16V` + `100nF` | 22 AWG Cam | Đo đúng **5.00V** trước khi cắm ESP |
| **W08** | Board Trái `J_LINK_L (3P)` | Board Phải `J_LINK_R (3P)` | 20/22 AWG (Đen/Cam/Đỏ) | Pin 1: `GND`, Pin 2: `5V_REG`, Pin 3: `VM_2S` |
| **W09** | `SS14 #1` & `SS14 #2` Anode | Catốt (vạch trắng) → Chân `5V (H2)` ESP1/2 | 24 AWG Cam | Chặn dòng ngược pin vào cổng USB-C |
| **W10** | Cầu chia áp `VM_2S—[100k]—+—[33k]—GND` | Chân `GPIO1 (B4)` trên ESP1 | 26 AWG Hồng | 8.7V → 2.16V (an toàn ADC `< 3.3V`) |

---

## Cụm 2 — Board Trái (`ESP1_FINGERS`): ESP32-S3 #1 + DRV8833 #1 & #2 + 4 Ngón Gập

- **Rào cái 2.54 mm trên mạch:** `2× 1×9P` (cho ESP32 #1, cổng USB hướng lên Row 1) + `4× 1×6P` (cho DRV8833 #1 & #2).
- **Domino KF128 (2.54 mm):** `J_PWR (2P)`, `J_LINK_L (3P)`, `J_M5..J_M8 (4× 2P)` ra 4 motor gập `GA12-5..8`.
- **Rào đực 2.54 mm (3P):** `H_ENC5..H_ENC8 (4× 3P)` theo thứ tự chân `Pin 1: 3V3_ESP1 | Pin 2: GND | Pin 3: C1`.

| Chân ESP1 | Hàng/Cột rào | Kết nối tới | Ghi chú |
| :--- | :--- | :--- | :--- |
| `5V` | `H2` | Sau `SS14 #1` (Catốt, ~4.7V) | Nuôi ESP1 khi chạy pin |
| `GND` | `H3` | GND sao Board Trái | Điểm nối đất chung |
| `3V3` | `H4` | Pin 1 của `H_ENC5..H_ENC8` | **CHỈ cấp 3.3V cho Encoder**, không nối sang ESP2 |
| `GPIO1` | `B4` | Điểm giữa cầu chia áp `100k / 33k` | Đo điện áp pin 2S |
| `GPIO3` | `B6` | Chân `EEP (nSLEEP)` của DRV1 & DRV2 + `10kΩ` GND | Mặc định kéo xuống khi reset |
| `GPIO4, 5` | `B7, B8` | `DRV1 IN1, IN2` → `J_M5 (2P)` | Ngón gập **FL** (`GA12-5`), Enc `GPIO2` |
| `GPIO6, 7` | `B9, B10` | `DRV1 IN3, IN4` → `J_M6 (2P)` | Ngón gập **FR** (`GA12-6`), Enc `GPIO12` |
| `GPIO8, 9` | `H5, H6` | `DRV2 IN1, IN2` → `J_M7 (2P)` | Ngón gập **RL** (`GA12-7`), Enc `GPIO13` |
| `GPIO10, 11` | `H7, H8` | `DRV2 IN3, IN4` → `J_M8 (2P)` | Ngón gập **RR** (`GA12-8`), Enc `RX44` |
| `TX43` | `B2` | Để trống | Giữ sạch UART boot log |

---

## Cụm 3 — Board Phải (`ESP2_SWING`): ESP32-S3 #2 + DRV8833 #3 & #4 + 4 Xoay Chân

- **Rào cái 2.54 mm trên mạch:** `2× 1×9P` (cho ESP32 #2) + `6× 1×6P` (cho DRV8833 #3, #4, #5).
- **Domino KF128 (2.54 mm):** `J_LINK_R (3P)`, `J_M1..J_M4 (4× 2P)` ra 4 motor xoay `GA12-1..4`, `J_VIB (2P)`, `J_VALVE (2P)`.
- **Rào đực 2.54 mm (3P):** `H_ENC1..H_ENC4 (4× 3P)` theo thứ tự chân `Pin 1: 3V3_ESP2 | Pin 2: GND | Pin 3: C1`.

| Chân ESP2 | Hàng/Cột rào | Kết nối tới | Ghi chú |
| :--- | :--- | :--- | :--- |
| `5V` | `H2` | Sau `SS14 #2` (Catốt, ~4.7V) | Nhận từ `J_LINK_R` Pin 2 |
| `GND` | `H3` | GND sao Board Phải | Nhận từ `J_LINK_R` Pin 1 |
| `3V3` | `H4` | Pin 1 của `H_ENC1..H_ENC4` + `10kΩ` lên `EEP` DRV3..5 | Cấp 3.3V cho Encoder Xoay |
| `GPIO4, 5` | `B7, B8` | `DRV3 IN1, IN2` → `J_M1 (2P)` | Xoay chân **FL** (`GA12-1`), Enc `GPIO1` |
| `GPIO6, 7` | `B9, B10` | `DRV3 IN3, IN4` → `J_M2 (2P)` | Xoay chân **FR** (`GA12-2`), Enc `GPIO12` |
| `GPIO8, 9` | `H5, H6` | `DRV4 IN1, IN2` → `J_M3 (2P)` | Xoay chân **RL** (`GA12-3`), Enc `GPIO13` |
| `GPIO10, 11` | `H7, H8` | `DRV4 IN3, IN4` → `J_M4 (2P)` | Xoay chân **RR** (`GA12-4`), Enc `RX44` |
| `TX43` | `B2` | Để trống | Giữ sạch UART boot log |

---

## Cụm 4 — Tải Phụ 5V Trên `DRV8833 #5`: Motor Rung N20 & Van Khí 5V

> **QUAN TRỌNG:** Chân `VCC` của `DRV8833 #5` **BẮT BUỘC nối vào rail `5V_REG`** (không nối `VM_2S`), hàn kèm tụ `220µF 16V` + `100nF` sát chân nguồn để bảo vệ Motor Rung N20 (3–6V) và Van 5V.

| Chân trên DRV8833 #5 | Kết nối tới | Tải & Domino 2P |
| :--- | :--- | :--- |
| `VCC` / `GND` | `5V_REG` (+ `220µF` + `100nF`) / `GND` | Cấp nguồn ổn áp 5.0V |
| `EEP (nSLEEP)` | Trở `10kΩ` lên `3V3_ESP2` | Luôn bật cầu H |
| `IN1` / `IN2` | `ESP2 GPIO2 (B5)` / `GND` cứng | Kênh A chạy PWM 1 chiều |
| `OUT1` / `OUT2` | Domino `J_VIB (2P)` | **Motor Rung N20** (hộp nhựa trắng Tầng 2) |
| `IN3` / `IN4` | `ESP2 GPIO3 (B6)` (+ `10kΩ` GND) / `GND` cứng | Kênh B đóng mở không giật khi reset |
| `OUT3` / `OUT4` | Domino `J_VALVE (2P)` | **Van khí / Bơm mini 5V** (Tầng 3) |
