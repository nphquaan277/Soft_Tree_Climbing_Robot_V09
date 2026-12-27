# Part List Đầy Đủ — Robot Leo Cây Mềm V09

File bảng tính Excel có công thức động đi kèm: [BOM_Robot_Leo_Cay_V09.xlsx](./BOM_Robot_Leo_Cay_V09.xlsx)

## 1. Linh kiện điện tử & Mạch công suất

| STT | Tên linh kiện | SL dùng | SL mua | Trạng thái | Ghi chú lắp đặt |
| :-: | :--- | :-: | :-: | :-: | :--- |
| 1 | **ESP32-S3 Super Mini (Board ESP1 & ESP2)** | 2 Cái | 2 Cái | Cần mua | Cắm trên rào cái 1x9P của Board Trái & Board Phải |
| 2 | **Mạch điều khiển động cơ DRV8833 Mini (2 cầu H)** | 5 Cái | 5 Cái | Đã có sẵn | DRV1..4 (2S->6V RMS motor), DRV5 (5V_REG cho N20 Rung + Van) |
| 3 | **Pin Coddar LiHV 2S 850mAh 70C (XT30 + JST-XH)** | 1 Viên | 1 Viên | Cần mua | Gắn tầng 2 tang_pin_nguon_V09 (7.4V-8.7V) |
| 4 | **Mạch bảo vệ BMS 2S HW-391 (20A)** | 1 Cái | 1 Cái | Cần mua | Gắn khe kẹp BMS tầng 2 (B+, BM, B-, P+, P-) |
| 5 | **Mạch hạ áp DC-DC Mini-560 Pro 5V (3A-5A)** | 1 Cái | 1 Cái | Cần mua | Hàn qua rào đực lên Board Trái tạo rail 5V_REG ổn định |
| 6 | **Công tắc gạt nguồn chính MTS-102 (3 chân)** | 1 Cái | 2 Cái | Cần mua | Gắn khe chữ U tầng 2 (có sẵn tán M6 đi kèm) |
| 7 | **Động cơ giảm tốc GA12-N20 6V có Encoder (350 PPR)** | 8 Cái | 8 Cái | Cần mua | 4 motor gập ngón (ESP1) + 4 motor xoay chân (ESP2) |
| 8 | **Động cơ rung N20 bọc hộp nhựa Trắng (3–6V)** | 1 Cái | 1 Cái | Cần mua | Gắn gá ga_N20_V09 tầng 2 -> chạy nguồn 5V_REG trên DRV5 |
| 9 | **Van khí / Bơm mini 5V DC** | 1 Cái | 1 Cái | Cần mua | Gắn tấm tầng 3 tam_tren_van_khi -> DRV5 OUT3/4 |
| 10 | **Mạch đục lỗ Perfboard 5x7 cm (2 mặt, 18x24 lỗ 2.54mm)** | 2 Tấm | 3 Tấm | Cần mua | 1 Board Trái + 1 Board Phải (nằm gọn trong vo_cover) |
| 11 | **Diode Schottky SS14 / 1N5819 (chống ngược USB-5V)** | 2 Con | 5 Con | Cần mua | D1, D2 chặn dòng ngược từ pin qua USB-C ESP32 |
| 12 | **Tụ hóa 220µF 16V (lọc nguồn VM_2S & 5V_REG)** | 4 Con | 10 Con | Cần mua | 2 tụ trên Board Trái + 2 tụ trên Board Phải |
| 13 | **Tụ gốm 100nF 50V (lọc nhiễu cao tần sát IC)** | 7 Con | 15 Con | Cần mua | Mỗi ESP32 (1) + mỗi DRV8833 (1) |
| 14 | **Điện trở 100kΩ & 33kΩ 1/4W (chia áp ADC GPIO1)** | 2 Con | 10 Con | Cần mua | 1 con 100kΩ + 1 con 33kΩ trên Board Trái (8.7V->2.16V) |
| 15 | **Điện trở 10kΩ & 4.7kΩ 1/4W (kéo nSLEEP / nFAULT / GPIO3)** | 6 Con | 20 Con | Cần mua | Giữ DRV8833 không giật khi ESP reset |

## 2. Rào cái, Rào đực, Domino KF128 (2.54 mm) & Dây điện

| STT | Tên vật tư đầu nối / dây | SL dùng | SL mua | Quy cách & Vị trí |
| :-: | :--- | :-: | :-: | :--- |
| 1 | **Rào cái 2.54mm (1x40P bẻ thành 4× 1x9P + 10× 1x6P)** | 3 Thanh 40P | 4 Thanh 40P | Tổng 96 lỗ (2× ESP32=36 + 5× DRV8833=60) giúp cắm tháo kiểm tra |
| 2 | **Rào đực thẳng 2.54mm (1x40P làm header 8× Encoder 3P + Mini-560)** | 2 Thanh 40P | 3 Thanh 40P | 8× header 3P (24 chân) + 4 chân Mini-560 + chân test |
| 3 | **Rào đực cong 90° 2.54mm (1x40P tùy chọn ra mép board)** | 1 Thanh 40P | 2 Thanh 40P | Tùy chọn hàn nằm ngang nếu dây Encoder đi sát mép nắp |
| 4 | **Domino mini KF128 2P bước 2.54mm (siết vít bắt dây motor & nguồn)** | 11 Cái | 15 Cái | J_PWR (1) + J_M1..M8 (8) + J_VIB (1) + J_VALVE (1) = 11 cái 2P |
| 5 | **Domino mini KF128 3P bước 2.54mm (cáp liên thông 2 Board)** | 2 Cái | 4 Cái | J_LINK_L (Board Trái) <-> J_LINK_R (Board Phải): GND, 5V_REG, VM_2S |
| 6 | **Giắc đực XT30U (nối dây từ BMS/công tắc vào Pin Coddar)** | 1 Cái | 2 Cái | Hoặc hàn dây từ BMS ra XT30 đực để tháo pin dễ dàng |
| 7 | **Đầu cos & vỏ nhựa Dupont / JST-XH 3P cái (cắm vào Encoder 3P)** | 8 Bộ | 12 Bộ | Bấm 8 giắc 3 dây vào Encoder GA12-N20 (3V3, GND, C1) |
| 8 | **Dây điện silicon 18 AWG (Đỏ & Đen - đường pin chính 20A)** | 1 Mét | 2 Mét | Đoạn W01, W02, W04, W05, W06 giữa Pin <-> HW-391 <-> MTS-102 |
| 9 | **Dây điện silicon 22 AWG (Đỏ, Đen, Cam - đường nguồn board 5V/2S)** | 2 Mét | 3 Mét | Đi dưới đáy Perfboard và liên thông J_LINK_L <-> J_LINK_R |
| 10 | **Dây điện 26–28 AWG nhiều màu (PWM, Encoder C1, ADC)** | 4 Mét | 6 Mét | Xanh dương (PWM), Xanh lá (3V3), Tím (C1), Hồng (ADC), Nâu (Motor) |
| 11 | **Ống co nhiệt phi 2mm / 4mm + Thiếc hàn + Nhựa thông** | 1 Bộ | 1 Bộ | Bọc đầu cốt XT30, MTS-102 và chống chập gầm PCB |

## 3. Ốc vít, Đai ốc (Tán), Trụ đồng & Phụ kiện cơ khí (Khớp 100% CAD V09)

| STT | Quy cách vật tư | SL dùng đúng | SL mua (dư) | Vị trí trên Robot V09 |
| :-: | :--- | :-: | :-: | :--- |
| 1 | **Ốc Inox 304 M2 × 4 mm (đầu cầu/dù)** | 40 Con | 80 Con | 16 bắt 2 Perfboard + 20 móc lò xo lưng ngón + 4 hãm bánh răng 10T |
| 2 | **Ốc Inox 304 M2 × 5 mm** | 64 Con | 100 Con | 48 nẹp giữ đệm (nep_giu_dem) + 8 nắp cover + 4 tì motor ngang + 4 trống cuốn dây |
| 3 | **Ốc Inox 304 M2 × 6 mm** | 12 Con | 30 Con | 8 bắt 2 vỏ cover vào khung + 4 tì hãm 4 motor xoay đứng |
| 4 | **Ốc Inox 304 M2 × 8 mm** | 12 Con | 30 Con | 4 bắt khung 4 motor đứng + 2 bắt khung ngang + 2 gá N20 + 4 móc lò xo gốc |
| 5 | **Ốc Inox 304 M2 × 10 mm** | 2 Con | 10 Con | 2 bắt 2 nắp kẹp BMS HW-391 (nap_kep_BMS_V09) |
| 6 | **Ốc Inox 304 M2 × 12 mm** | 9 Con | 20 Con | 8 bắt 4 nắp kẹp ổ xoay (nap_kep_o_xoay) + 1 chốt chặn pin tháo nhanh |
| 7 | **Ốc Inox 304 M2 × 14 mm** | 12 Con | 20 Con | Trục 3 khớp gập ngón J1, J2, J3 xuyên bạc đạn MR52ZZ (4 chân × 3) |
| 8 | **Ốc Inox 304 M2 × 16 mm** | 4 Con | 10 Con | Trục puly bạc đạn MR52ZZ trong 4 gốc chân thumb_goc_chan |
| 9 | **Ốc Inox 304 M3 × 8 mm** | 8 Con | 20 Con | 4 bắt sàn đáy vào trụ M3×35 + 4 bắt tấm tầng 3 vào trụ M3×25 |
| 10 | **Ốc Inox 304 M3 × 20 mm** | 8 Con | 20 Con | 8 con bắt 4 ổ xoay chân o_xoay_chan xuyên qua sàn đáy |
| 11 | **Đai ốc (Tán) M2 thường Inox 304** | 13 Con | 40 Con | ga_N20 (2) + BMS (2) + chốt pin (1) + nắp kẹp ổ xoay (8) — vừa hốc chìm |
| 12 | **Đai ốc chống tuột Nyloc M2** | 16 Con | 30 Con | Khóa 12 trục khớp ngón + 4 trục puly để siết vừa tới không rơ |
| 13 | **Đai ốc (Tán) M3 thường Inox 304** | 8 Con | 20 Con | 8 con cho ốc M3×20 giữ 4 ổ xoay chân |
| 14 | **Trụ đồng lục giác M3 × 35 mm (Đực–Cái)** | 4 Cái | 6 Cái | 4 góc Tầng 1 giữa frame_bottom & tang_pin_nguon |
| 15 | **Trụ đồng lục giác M3 × 25 mm (Cái–Cái)** | 4 Cái | 6 Cái | 4 góc Tầng 2 giữa tang_pin_nguon & tam_tren_van_khi |
| 16 | **Trụ đồng lục giác M2 × 5 mm (Cái–Cái)** | 8 Cái | 12 Cái | Nâng 2 bo Perfboard 5×7 bên trong 2 hộp vo_cover |
| 17 | **Bạc đạn sắt MR52ZZ (2 × 5 × 2.5 mm)** | 16 Viên | 20 Viên | BẮT BUỘC MUA NGOÀI (3 khớp + 1 puly mỗi chân × 4 chân) |
| 18 | **Lò xo kéo mini (Ø0.3 × 2.5 × 12 mm)** | 12 Cái | 20 Cái | Hồi vị duỗi thẳng 3 khớp ngón × 4 chân |
| 19 | **Dây dù PE bện (Ø0.45–0.6 mm) + Ống khí silicon (OD 2.5–2.8 mm)** | 1 Bộ | 1 Bộ | 1m dây gân tendon + 2m ống khí dẫn lên đệm mềm |
| 20 | **Dây rút nhựa nhỏ bản 2.5 mm** | 2 Sợi | 20 Sợi | Luồn khe đáy ga_N20 ôm chặt hộp nhựa N20 rung |
| 21 | **Bộ 84 chi tiết In 3D (24 file STL V09) + Silicone đúc đệm mềm** | 1 Bộ | 1 Bộ | In PETG/PLA+ + đúc đệm mềm từ khuon_dot_1 & khuon_dot_3 |
