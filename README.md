# Robot Leo Cây Mềm V09 — Hệ Thống Điều Khiển Theo Địa Chỉ MAC (FastAPI + ESP32-S3)

Dự án hoàn chỉnh cho **Robot Leo Cây Mềm V09** sử dụng **2× ESP32-S3 Super Mini** và **5× DRV8833**, định tuyến điều khiển theo **địa chỉ MAC WiFi thật** qua **Python FastAPI WebSocket Relay**, hỗ trợ chạy cả **Local LAN** lẫn **Cloud (Render.com + GitHub Pages)**.

---

## Cấu Trúc Thư Mục Repository

- `backend/`: Server **Python FastAPI** (`main.py`, `requirements.txt`, `test_backend.py`) phục vụ WebSocket `/ws`, REST API (`/health`, `/api/devices`, `/api/command`, `/api/estop`) và tự phục vụ giao diện web tại `/`.
- `frontend/`: Giao diện điều khiển tách chuẩn `index.html`, `css/style.css`, `js/app.js` và bộ ảnh `assets/*.png`.
- `docs/`: Bản đồng bộ từ `frontend/` để bật trực tiếp **GitHub Pages** (`Settings → Pages → main /docs`).
- `firmware/`: 2 sketch Arduino IDE tự chứa 100%:
  - `firmware/esp1_left_fingers/esp1_left_fingers.ino` (Board Trái `-X`: 4 motor gập ngón + 4 Encoder + đo áp pin 2S `GPIO1`)
  - `firmware/esp2_right_swing_aux/esp2_right_swing_aux.ino` (Board Phải `+X`: 4 motor xoay chân + 4 Encoder + Motor rung N20 5V + Van khí 5V)
- `hardware/`:
  - `hardware/diagrams/`: 3 ảnh sơ đồ độ phân giải cao (Đi dây tổng thể, Bản đồ hàn Perfboard 5×7 cm Top & Mirrored Bottom, Sơ đồ chân từng cụm).
  - `hardware/So_Do_Di_Day_Va_Chan_Tung_Cum_V09.md`: Bảng đấu dây & quy trình đo nguội trước khi cắm ESP32.
  - `hardware/bom/BOM_Robot_Leo_Cay_V09.xlsx` & `hardware/bom/PART_LIST_V09.md`: Bảng Part List & Dự toán Excel công thức động 5 sheet (Điện tử, Rào cái/đực + Domino KF128 2.54 mm, Ốc vít/Tán/Trụ đồng/Cơ khí, Bảng phân chân GPIO).
- `render.yaml`: Cấu hình deploy nhanh lên **Render.com** (`uvicorn main:app`).

---

## 1. Sơ Đồ Kỹ Thuật & Phân Chân Từng Cụm

### Sơ đồ đi dây tổng thể 3 tầng & Domino KF128 (2.54 mm)
![Sơ đồ đi dây tổng thể V09](./hardware/diagrams/01_So_Do_Di_Day_Tong_The_V09.png)

### Bản đồ hàn Perfboard 5×7 cm (Mặt trên & Mặt đáy lật gương)
![Bản đồ hàn Perfboard 5x7 V09](./hardware/diagrams/02_Ban_Do_Han_Perfboard_5x7_V09.png)

### Sơ đồ chân chi tiết từng cụm (Nguồn 2S · ESP1 · ESP2 · Tải 5V DRV5)
![Sơ đồ chân từng cụm V09](./hardware/diagrams/03_So_Do_Chan_Tung_Cum_V09.png)

---

## 2. Chạy Backend Python FastAPI (Local LAN & Cloud Render)

### A. Chạy ngay trên máy tính (Local LAN)
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```
Mở trình duyệt vào `http://localhost:8000` (hoặc IP LAN của máy tính) — giao diện tự kết nối WebSocket `/ws`.

### B. Deploy lên Render.com + GitHub Pages
1. Push repository này lên GitHub.
2. Vào **Render.com → New + → Blueprint** trỏ tới repo (Render tự đọc `render.yaml`, chạy `uvicorn main:app --host 0.0.0.0 --port $PORT`).
3. Trên GitHub repo: vào **Settings → Pages → Source: Deploy from a branch → `main` / `/docs`** để bật trang điều khiển tĩnh.
4. Dán URL `wss://<ten-app>.onrender.com/ws` vào ô kết nối trên trang GitHub Pages.

---

## 3. Nạp Code `.ino` & Kết Nối Theo MAC ESP32

1. Cài 2 thư viện trong Arduino IDE Library Manager: **WebSockets** (Markus Sattler `>= 2.4.1`) và **ArduinoJson** (Benoit Blanchon `>= 7.0.0`).
2. Chọn Board: **ESP32S3 Dev Module** và bật **USB CDC On Boot: Enabled**.
3. Sửa WiFi + host trong `common_protocol.h` (nằm sẵn ngay trong từng thư mục sketch), hoặc nạp xong mở **Serial Monitor (115200 baud)** gõ:
   - `WIFI <ssid> <pass>`
   - Chạy Local LAN: `WS 192.168.1.50 8000 /ws 0`
   - Chạy Render WSS: `WS <ten-app>.onrender.com 443 /ws 1`
   - Xem địa chỉ MAC thật: gõ `MAC` (ví dụ `24:58:7C:AA:11:01`).
4. Khi robot bật nguồn, 2 MAC tự đăng ký lên FastAPI và hiện trong bảng **Thiết bị tự nhận diện trên mạng** → bấm **Gán ESP1 / Gán ESP2** chỉ với 1 click.
