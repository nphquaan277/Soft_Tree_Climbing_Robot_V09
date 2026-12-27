"""
generate_bom_excel.py — Xuat Part List & Du Toan BOM Robot Leo Cay V09 (.xlsx + .md)
100% dung cong thuc Excel dong (=SUM, =SUMIF, =C*D, =ROUNDUP, tham chieu cheo giua cac sheet).
"""
import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE_DIR = r"D:\Robot\ClimbingTreeRobot\V09_moi\Soft_Tree_Climbing_Robot_V09_GitHub"
BOM_DIR  = os.path.join(BASE_DIR, "hardware", "bom")
os.makedirs(BOM_DIR, exist_ok=True)
XLSX_PATH = os.path.join(BOM_DIR, "BOM_Robot_Leo_Cay_V09.xlsx")
MD_PATH   = os.path.join(BOM_DIR, "PART_LIST_V09.md")

FONT_FAMILY = "Segoe UI"
THIN = Side(border_style="thin", color="CBD5E1")
BORDER_ALL = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
FILL_HEADER = PatternFill("solid", fgColor="0F172A")
FILL_SUBHDR = PatternFill("solid", fgColor="1E3A8A")
FILL_TOTAL  = PatternFill("solid", fgColor="FEF3C7")
FILL_ZEBRA  = PatternFill("solid", fgColor="F8FAFC")
FILL_HAVE   = PatternFill("solid", fgColor="DCFCE7")
FONT_HDR    = Font(name=FONT_FAMILY, size=10, bold=True, color="FFFFFF")
FONT_TITLE  = Font(name=FONT_FAMILY, size=13, bold=True, color="0F172A")
FONT_BOLD   = Font(name=FONT_FAMILY, size=10, bold=True, color="0F172A")
FONT_REG    = Font(name=FONT_FAMILY, size=10, bold=False, color="0F172A")
FMT_VND     = '#,##0 "₫"'


def style_sheet_table(ws, title, headers, rows_data, col_widths, has_price=True):
    ws.views.sheetView[0].showGridLines = True
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
    ws["A1"] = title
    ws["A1"].font = FONT_TITLE
    ws["A1"].alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 28

    hdr_row = 3
    ws.row_dimensions[hdr_row].height = 26
    for col_idx, h in enumerate(headers, start=1):
        cell = ws.cell(row=hdr_row, column=col_idx, value=h)
        cell.font = FONT_HDR
        cell.fill = FILL_HEADER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER_ALL

    start_data = 4
    for r_offset, row_vals in enumerate(rows_data):
        r = start_data + r_offset
        ws.row_dimensions[r].height = 24
        is_have = any(str(v).strip() == "Đã có sẵn" for v in row_vals)
        for c_idx, val in enumerate(row_vals, start=1):
            cell = ws.cell(row=r, column=c_idx, value=val)
            cell.font = FONT_REG
            cell.border = BORDER_ALL
            if is_have:
                cell.fill = FILL_HAVE
            elif r_offset % 2 == 1:
                cell.fill = FILL_ZEBRA

            if has_price:
                if c_idx in (1, 3, 4, 5, 8):
                    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                elif c_idx in (6, 7):
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                    cell.number_format = FMT_VND
                else:
                    cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
            else:
                cell.alignment = Alignment(horizontal="left" if c_idx >= 3 else "center", vertical="center", wrap_text=True)

    last_data = start_data + len(rows_data) - 1
    ws.freeze_panes = "A4"
    ws.auto_filter.ref = f"A3:{get_column_letter(len(headers))}{last_data}"

    for idx, w in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w
    return start_data, last_data


def build_excel():
    wb = openpyxl.Workbook()
    # Sheet 1: Tong_Hop_Du_Toan (fill sau khi co row range cac sheet)
    ws_sum = wb.active
    ws_sum.title = "Tong_Hop_Du_Toan"

    # ==========================================================================
    # SHEET 2: Linh_Kien_Dien_Tu
    # Cols: A=STT, B=Ten linh kien, C=Don vi, D=SL dung, E=SL mua du, F=Don gia, G=Thanh tien(=E*F), H=Tinh trang, I=Vi tri & Ghi chu
    # ==========================================================================
    ws_elec = wb.create_sheet("Linh_Kien_Dien_Tu")
    elec_items = [
        ("ESP32-S3 Super Mini (Board ESP1 & ESP2)", "Cái", 2, 2, 95000, "Cần mua", "Cắm trên rào cái 1x9P của Board Trái & Board Phải"),
        ("Mạch điều khiển động cơ DRV8833 Mini (2 cầu H)", "Cái", 5, 5, 25000, "Đã có sẵn", "DRV1..4 (2S->6V RMS motor), DRV5 (5V_REG cho N20 Rung + Van)"),
        ("Pin Coddar LiHV 2S 850mAh 70C (XT30 + JST-XH)", "Viên", 1, 1, 290000, "Cần mua", "Gắn tầng 2 tang_pin_nguon_V09 (7.4V-8.7V)"),
        ("Mạch bảo vệ BMS 2S HW-391 (20A)", "Cái", 1, 1, 35000, "Cần mua", "Gắn khe kẹp BMS tầng 2 (B+, BM, B-, P+, P-)"),
        ("Mạch hạ áp DC-DC Mini-560 Pro 5V (3A-5A)", "Cái", 1, 1, 45000, "Cần mua", "Hàn qua rào đực lên Board Trái tạo rail 5V_REG ổn định"),
        ("Công tắc gạt nguồn chính MTS-102 (3 chân)", "Cái", 1, 2, 10000, "Cần mua", "Gắn khe chữ U tầng 2 (có sẵn tán M6 đi kèm)"),
        ("Động cơ giảm tốc GA12-N20 6V có Encoder (350 PPR)", "Cái", 8, 8, 125000, "Cần mua", "4 motor gập ngón (ESP1) + 4 motor xoay chân (ESP2)"),
        ("Động cơ rung N20 bọc hộp nhựa Trắng (3–6V)", "Cái", 1, 1, 48000, "Cần mua", "Gắn gá ga_N20_V09 tầng 2 -> chạy nguồn 5V_REG trên DRV5"),
        ("Van khí / Bơm mini 5V DC", "Cái", 1, 1, 75000, "Cần mua", "Gắn tấm tầng 3 tam_tren_van_khi -> DRV5 OUT3/4"),
        ("Mạch đục lỗ Perfboard 5x7 cm (2 mặt, 18x24 lỗ 2.54mm)", "Tấm", 2, 3, 12000, "Cần mua", "1 Board Trái + 1 Board Phải (nằm gọn trong vo_cover)"),
        ("Diode Schottky SS14 / 1N5819 (chống ngược USB-5V)", "Con", 2, 5, 2000, "Cần mua", "D1, D2 chặn dòng ngược từ pin qua USB-C ESP32"),
        ("Tụ hóa 220µF 16V (lọc nguồn VM_2S & 5V_REG)", "Con", 4, 10, 2000, "Cần mua", "2 tụ trên Board Trái + 2 tụ trên Board Phải"),
        ("Tụ gốm 100nF 50V (lọc nhiễu cao tần sát IC)", "Con", 7, 15, 1000, "Cần mua", "Mỗi ESP32 (1) + mỗi DRV8833 (1)"),
        ("Điện trở 100kΩ & 33kΩ 1/4W (chia áp ADC GPIO1)", "Con", 2, 10, 500, "Cần mua", "1 con 100kΩ + 1 con 33kΩ trên Board Trái (8.7V->2.16V)"),
        ("Điện trở 10kΩ & 4.7kΩ 1/4W (kéo nSLEEP / nFAULT / GPIO3)", "Con", 6, 20, 500, "Cần mua", "Giữ DRV8833 không giật khi ESP reset"),
    ]
    elec_rows = []
    for idx, (name, unit, qty_use, qty_buy, price, status, note) in enumerate(elec_items, start=1):
        r = 3 + idx
        # Thanh tien chi tinh cho mon "Can mua"; neu "Da co san" thi de =IF(H="Đã có sẵn",0,E*F)
        formula = f'=IF(H{r}="Đã có sẵn",0,E{r}*F{r})'
        elec_rows.append([idx, name, unit, qty_use, qty_buy, price, formula, status, note])
    e_s, e_e = style_sheet_table(
        ws_elec,
        "SHEET 2: LINH KIỆN ĐIỆN TỬ & MẠCH CÔNG SUẤT — ROBOT LEO CÂY V09",
        ["STT", "Tên linh kiện", "Đơn vị", "SL dùng", "SL mua (dư)", "Đơn giá (VNĐ)", "Thành tiền (VNĐ)", "Tình trạng", "Vị trí & Ghi chú kỹ thuật"],
        elec_rows,
        [6, 44, 10, 10, 12, 16, 18, 13, 48],
    )
    e_tot = e_e + 1
    ws_elec.cell(row=e_tot, column=2, value="TỔNG CHI PHÍ LINH KIỆN ĐIỆN TỬ (MUA THÊM)").font = FONT_BOLD
    ws_elec.cell(row=e_tot, column=4, value=f"=SUM(D{e_s}:D{e_e})").font = FONT_BOLD
    ws_elec.cell(row=e_tot, column=5, value=f"=SUM(E{e_s}:E{e_e})").font = FONT_BOLD
    c_et = ws_elec.cell(row=e_tot, column=7, value=f"=SUM(G{e_s}:G{e_e})")
    c_et.font = FONT_BOLD; c_et.number_format = FMT_VND
    for c in range(1, 10):
        cell = ws_elec.cell(row=e_tot, column=c)
        cell.fill = FILL_TOTAL; cell.border = BORDER_ALL

    # ==========================================================================
    # SHEET 3: Dau_Noi_Rao_Domino_Day
    # ==========================================================================
    ws_conn = wb.create_sheet("Dau_Noi_Rao_Domino_Day")
    conn_items = [
        ("Rào cái 2.54mm (1x40P bẻ thành 4× 1x9P + 10× 1x6P)", "Thanh 40P", 3, 4, 5000, "Cần mua", "Tổng 96 lỗ (2× ESP32=36 + 5× DRV8833=60) giúp cắm tháo kiểm tra"),
        ("Rào đực thẳng 2.54mm (1x40P làm header 8× Encoder 3P + Mini-560)", "Thanh 40P", 2, 3, 3000, "Cần mua", "8× header 3P (24 chân) + 4 chân Mini-560 + chân test"),
        ("Rào đực cong 90° 2.54mm (1x40P tùy chọn ra mép board)", "Thanh 40P", 1, 2, 4000, "Cần mua", "Tùy chọn hàn nằm ngang nếu dây Encoder đi sát mép nắp"),
        ("Domino mini KF128 2P bước 2.54mm (siết vít bắt dây motor & nguồn)", "Cái", 11, 15, 3000, "Cần mua", "J_PWR (1) + J_M1..M8 (8) + J_VIB (1) + J_VALVE (1) = 11 cái 2P"),
        ("Domino mini KF128 3P bước 2.54mm (cáp liên thông 2 Board)", "Cái", 2, 4, 4000, "Cần mua", "J_LINK_L (Board Trái) <-> J_LINK_R (Board Phải): GND, 5V_REG, VM_2S"),
        ("Giắc đực XT30U (nối dây từ BMS/công tắc vào Pin Coddar)", "Cái", 1, 2, 12000, "Cần mua", "Hoặc hàn dây từ BMS ra XT30 đực để tháo pin dễ dàng"),
        ("Đầu cos & vỏ nhựa Dupont / JST-XH 3P cái (cắm vào Encoder 3P)", "Bộ", 8, 12, 3500, "Cần mua", "Bấm 8 giắc 3 dây vào Encoder GA12-N20 (3V3, GND, C1)"),
        ("Dây điện silicon 18 AWG (Đỏ & Đen - đường pin chính 20A)", "Mét", 1, 2, 12000, "Cần mua", "Đoạn W01, W02, W04, W05, W06 giữa Pin <-> HW-391 <-> MTS-102"),
        ("Dây điện silicon 22 AWG (Đỏ, Đen, Cam - đường nguồn board 5V/2S)", "Mét", 2, 3, 6000, "Cần mua", "Đi dưới đáy Perfboard và liên thông J_LINK_L <-> J_LINK_R"),
        ("Dây điện 26–28 AWG nhiều màu (PWM, Encoder C1, ADC)", "Mét", 4, 6, 4000, "Cần mua", "Xanh dương (PWM), Xanh lá (3V3), Tím (C1), Hồng (ADC), Nâu (Motor)"),
        ("Ống co nhiệt phi 2mm / 4mm + Thiếc hàn + Nhựa thông", "Bộ", 1, 1, 35000, "Cần mua", "Bọc đầu cốt XT30, MTS-102 và chống chập gầm PCB"),
    ]
    conn_rows = []
    for idx, (name, unit, qty_use, qty_buy, price, status, note) in enumerate(conn_items, start=1):
        r = 3 + idx
        conn_rows.append([idx, name, unit, qty_use, qty_buy, price, f'=IF(H{r}="Đã có sẵn",0,E{r}*F{r})', status, note])
    c_s, c_e = style_sheet_table(
        ws_conn,
        "SHEET 3: ĐẦU NỐI RÀO CÁI / RÀO ĐỰC / DOMINO KF128 (2.54mm) & DÂY ĐIỆN",
        ["STT", "Tên vật tư đầu nối / dây", "Đơn vị", "SL dùng", "SL mua (dư)", "Đơn giá (VNĐ)", "Thành tiền (VNĐ)", "Tình trạng", "Vị trí & Quy cách đấu nối"],
        conn_rows,
        [6, 46, 12, 10, 12, 16, 18, 13, 48],
    )
    c_tot = c_e + 1
    ws_conn.cell(row=c_tot, column=2, value="TỔNG CHI PHÍ RÀO CÁI / ĐỰC / DOMINO / DÂY").font = FONT_BOLD
    ws_conn.cell(row=c_tot, column=4, value=f"=SUM(D{c_s}:D{c_e})").font = FONT_BOLD
    ws_conn.cell(row=c_tot, column=5, value=f"=SUM(E{c_s}:E{c_e})").font = FONT_BOLD
    cc = ws_conn.cell(row=c_tot, column=7, value=f"=SUM(G{c_s}:G{c_e})")
    cc.font = FONT_BOLD; cc.number_format = FMT_VND
    for col in range(1, 10):
        cell = ws_conn.cell(row=c_tot, column=col)
        cell.fill = FILL_TOTAL; cell.border = BORDER_ALL

    # ==========================================================================
    # SHEET 4: Oc_Vit_Tan_Tru_Dong_Co_Khi (Khớp 100% CAD V09!)
    # ==========================================================================
    ws_mech = wb.create_sheet("Oc_Vit_Tan_Tru_Dong_Co_Khi")
    mech_items = [
        ("Ốc Inox 304 M2 × 4 mm (đầu cầu/dù)", "Con", 40, 80, 400, "Cần mua", "16 bắt 2 Perfboard + 20 móc lò xo lưng ngón + 4 hãm bánh răng 10T"),
        ("Ốc Inox 304 M2 × 5 mm", "Con", 64, 100, 450, "Cần mua", "48 nẹp giữ đệm (nep_giu_dem) + 8 nắp cover + 4 tì motor ngang + 4 trống cuốn dây"),
        ("Ốc Inox 304 M2 × 6 mm", "Con", 12, 30, 500, "Cần mua", "8 bắt 2 vỏ cover vào khung + 4 tì hãm 4 motor xoay đứng"),
        ("Ốc Inox 304 M2 × 8 mm", "Con", 12, 30, 550, "Cần mua", "4 bắt khung 4 motor đứng + 2 bắt khung ngang + 2 gá N20 + 4 móc lò xo gốc"),
        ("Ốc Inox 304 M2 × 10 mm", "Con", 2, 10, 600, "Cần mua", "2 bắt 2 nắp kẹp BMS HW-391 (nap_kep_BMS_V09)"),
        ("Ốc Inox 304 M2 × 12 mm", "Con", 9, 20, 650, "Cần mua", "8 bắt 4 nắp kẹp ổ xoay (nap_kep_o_xoay) + 1 chốt chặn pin tháo nhanh"),
        ("Ốc Inox 304 M2 × 14 mm", "Con", 12, 20, 700, "Cần mua", "Trục 3 khớp gập ngón J1, J2, J3 xuyên bạc đạn MR52ZZ (4 chân × 3)"),
        ("Ốc Inox 304 M2 × 16 mm", "Con", 4, 10, 750, "Cần mua", "Trục puly bạc đạn MR52ZZ trong 4 gốc chân thumb_goc_chan"),
        ("Ốc Inox 304 M3 × 8 mm", "Con", 8, 20, 700, "Cần mua", "4 bắt sàn đáy vào trụ M3×35 + 4 bắt tấm tầng 3 vào trụ M3×25"),
        ("Ốc Inox 304 M3 × 20 mm", "Con", 8, 20, 900, "Cần mua", "8 con bắt 4 ổ xoay chân o_xoay_chan xuyên qua sàn đáy"),
        ("Đai ốc (Tán) M2 thường Inox 304", "Con", 13, 40, 300, "Cần mua", "ga_N20 (2) + BMS (2) + chốt pin (1) + nắp kẹp ổ xoay (8) — vừa hốc chìm"),
        ("Đai ốc chống tuột Nyloc M2", "Con", 16, 30, 800, "Cần mua", "Khóa 12 trục khớp ngón + 4 trục puly để siết vừa tới không rơ"),
        ("Đai ốc (Tán) M3 thường Inox 304", "Con", 8, 20, 400, "Cần mua", "8 con cho ốc M3×20 giữ 4 ổ xoay chân"),
        ("Trụ đồng lục giác M3 × 35 mm (Đực–Cái)", "Cái", 4, 6, 4500, "Cần mua", "4 góc Tầng 1 giữa frame_bottom & tang_pin_nguon"),
        ("Trụ đồng lục giác M3 × 25 mm (Cái–Cái)", "Cái", 4, 6, 3500, "Cần mua", "4 góc Tầng 2 giữa tang_pin_nguon & tam_tren_van_khi"),
        ("Trụ đồng lục giác M2 × 5 mm (Cái–Cái)", "Cái", 8, 12, 2500, "Cần mua", "Nâng 2 bo Perfboard 5×7 bên trong 2 hộp vo_cover"),
        ("Bạc đạn sắt MR52ZZ (2 × 5 × 2.5 mm)", "Viên", 16, 20, 7500, "Cần mua", "BẮT BUỘC MUA NGOÀI (3 khớp + 1 puly mỗi chân × 4 chân)"),
        ("Lò xo kéo mini (Ø0.3 × 2.5 × 12 mm)", "Cái", 12, 20, 3000, "Cần mua", "Hồi vị duỗi thẳng 3 khớp ngón × 4 chân"),
        ("Dây dù PE bện (Ø0.45–0.6 mm) + Ống khí silicon (OD 2.5–2.8 mm)", "Bộ", 1, 1, 35000, "Cần mua", "1m dây gân tendon + 2m ống khí dẫn lên đệm mềm"),
        ("Dây rút nhựa nhỏ bản 2.5 mm", "Sợi", 2, 20, 300, "Cần mua", "Luồn khe đáy ga_N20 ôm chặt hộp nhựa N20 rung"),
        ("Bộ 84 chi tiết In 3D (24 file STL V09) + Silicone đúc đệm mềm", "Bộ", 1, 1, 350000, "Cần mua", "In PETG/PLA+ + đúc đệm mềm từ khuon_dot_1 & khuon_dot_3"),
    ]
    mech_rows = []
    for idx, (name, unit, qty_use, qty_buy, price, status, note) in enumerate(mech_items, start=1):
        r = 3 + idx
        mech_rows.append([idx, name, unit, qty_use, qty_buy, price, f'=IF(H{r}="Đã có sẵn",0,E{r}*F{r})', status, note])
    m_s, m_e = style_sheet_table(
        ws_mech,
        "SHEET 4: ỐC VÍT, ĐAI ỐC (TÁN), TRỤ ĐỒNG & PHỤ KIỆN CƠ KHÍ V09 (ĐỐI CHIẾU CAD)",
        ["STT", "Quy cách vật tư cơ khí", "Đơn vị", "SL dùng đúng", "SL mua (dư)", "Đơn giá (VNĐ)", "Thành tiền (VNĐ)", "Tình trạng", "Vị trí lắp đặt trên CAD V09"],
        mech_rows,
        [6, 46, 10, 13, 13, 16, 18, 13, 52],
    )
    m_tot = m_e + 1
    ws_mech.cell(row=m_tot, column=2, value="TỔNG CHI PHÍ ỐC VÍT / TÁN / TRỤ ĐỒNG / CƠ KHÍ").font = FONT_BOLD
    ws_mech.cell(row=m_tot, column=4, value=f"=SUM(D{m_s}:D{m_e})").font = FONT_BOLD
    ws_mech.cell(row=m_tot, column=5, value=f"=SUM(E{m_s}:E{m_e})").font = FONT_BOLD
    cm = ws_mech.cell(row=m_tot, column=7, value=f"=SUM(G{m_s}:G{m_e})")
    cm.font = FONT_BOLD; cm.number_format = FMT_VND
    for col in range(1, 10):
        cell = ws_mech.cell(row=m_tot, column=col)
        cell.fill = FILL_TOTAL; cell.border = BORDER_ALL

    # ==========================================================================
    # SHEET 5: Phan_Chan_GPIO_Va_Domino
    # ==========================================================================
    ws_pin = wb.create_sheet("Phan_Chan_GPIO_Va_Domino")
    pin_rows = [
        ["Cụm Nguồn", "J_PWR (Domino 2P)", "Pin 1: VM_2S | Pin 2: GND", "18 AWG Đỏ / Đen", "Từ MTS-102 Pin 3 & BMS P−"],
        ["Liên thông", "J_LINK_L <-> J_LINK_R (3P)", "Pin 1: GND | Pin 2: 5V_REG | Pin 3: VM_2S", "20–22 AWG", "Truyền 3 đường nguồn sang Board Phải"],
        ["ESP1 (Trái)", "GPIO1 (ADC1_CH0)", "Điểm giữa 100kΩ / 33kΩ", "26 AWG Hồng", "Đo điện áp pin 2S (< 6.60V tự cắt)"],
        ["ESP1 (Trái)", "GPIO3 (nSLEEP)", "EEP của DRV1 & DRV2 + 10kΩ GND", "26 AWG Xanh", "Bật/tắt tầng công suất gập ngón"],
        ["ESP1 (Trái)", "GPIO4, 5 -> DRV1 IN1,2", "Domino J_M5 (2P): Motor GA12-5 (Fold FL)", "24–26 AWG Nâu", "Encoder C1 -> H_ENC5 Pin 3 (GPIO2)"],
        ["ESP1 (Trái)", "GPIO6, 7 -> DRV1 IN3,4", "Domino J_M6 (2P): Motor GA12-6 (Fold FR)", "24–26 AWG Nâu", "Encoder C1 -> H_ENC6 Pin 3 (GPIO12)"],
        ["ESP1 (Trái)", "GPIO8, 9 -> DRV2 IN1,2", "Domino J_M7 (2P): Motor GA12-7 (Fold RL)", "24–26 AWG Nâu", "Encoder C1 -> H_ENC7 Pin 3 (GPIO13)"],
        ["ESP1 (Trái)", "GPIO10, 11 -> DRV2 IN3,4", "Domino J_M8 (2P): Motor GA12-8 (Fold RR)", "24–26 AWG Nâu", "Encoder C1 -> H_ENC8 Pin 3 (RX44)"],
        ["ESP2 (Phải)", "GPIO4, 5 -> DRV3 IN1,2", "Domino J_M1 (2P): Motor GA12-1 (Swing FL)", "24–26 AWG Nâu", "Encoder C1 -> H_ENC1 Pin 3 (GPIO1)"],
        ["ESP2 (Phải)", "GPIO6, 7 -> DRV3 IN3,4", "Domino J_M2 (2P): Motor GA12-2 (Swing FR)", "24–26 AWG Nâu", "Encoder C1 -> H_ENC2 Pin 3 (GPIO12)"],
        ["ESP2 (Phải)", "GPIO8, 9 -> DRV4 IN1,2", "Domino J_M3 (2P): Motor GA12-3 (Swing RL)", "24–26 AWG Nâu", "Encoder C1 -> H_ENC3 Pin 3 (GPIO13)"],
        ["ESP2 (Phải)", "GPIO10, 11 -> DRV4 IN3,4", "Domino J_M4 (2P): Motor GA12-4 (Swing RR)", "24–26 AWG Nâu", "Encoder C1 -> H_ENC4 Pin 3 (RX44)"],
        ["ESP2 (Phải)", "GPIO2 -> DRV5 IN1 (IN2=GND)", "Domino J_VIB (2P): Motor Rung N20", "24 AWG Ngọc", "DRV5 VCC chạy 5V_REG (tuyệt đối không 2S!)"],
        ["ESP2 (Phải)", "GPIO3 (+10k GND) -> DRV5 IN3", "Domino J_VALVE (2P): Van Khí / Bơm 5V", "24 AWG Ngọc", "IN4=GND, cấp 5V_REG trên DRV5"],
    ]
    style_sheet_table(
        ws_pin,
        "SHEET 5: BẢNG PHÂN CHÂN GPIO, HEADER & DOMINO KF128 (CHUẨN ĐẤU DÂY V09)",
        ["Cụm / Board", "Chân GPIO / Cổng Domino", "Đích kết nối", "Dây khuyên dùng", "Ghi chú an toàn"],
        pin_rows,
        [15, 30, 40, 18, 48],
        has_price=False,
    )

    # ==========================================================================
    # SHEET 1: Tong_Hop_Du_Toan (Cong thuc cheo toi 3 sheet!)
    # ==========================================================================
    sum_rows = [
        [1, "Linh kiện điện tử & Mạch công suất (lọc trừ món đã có sẵn)", "Mục",
         f"=COUNTA(Linh_Kien_Dien_Tu!B{e_s}:B{e_e})", f"=Linh_Kien_Dien_Tu!E{e_tot}",
         f'=SUMIF(Linh_Kien_Dien_Tu!H{e_s}:H{e_e},"Đã có sẵn",Linh_Kien_Dien_Tu!E{e_s}:E{e_e})',
         f"=Linh_Kien_Dien_Tu!G{e_tot}", "Đã tự loại trừ 5× DRV8833 có sẵn = 0 ₫"],
        [2, "Rào cái 2.54mm / Rào đực / Domino KF128 / Giắc / Dây điện", "Mục",
         f"=COUNTA(Dau_Noi_Rao_Domino_Day!B{c_s}:B{c_e})", f"=Dau_Noi_Rao_Domino_Day!E{c_tot}",
         f'=SUMIF(Dau_Noi_Rao_Domino_Day!H{c_s}:H{c_e},"Đã có sẵn",Dau_Noi_Rao_Domino_Day!E{c_s}:E{c_e})',
         f"=Dau_Noi_Rao_Domino_Day!G{c_tot}", "Đủ cắm tháo 2 ESP32, 5 DRV8833, 13 Domino 2P/3P, 8 Encoder"],
        [3, "Ốc vít M2/M3, Tán, Trụ đồng, MR52ZZ, Lò xo & Bộ in 3D", "Mục",
         f"=COUNTA(Oc_Vit_Tan_Tru_Dong_Co_Khi!B{m_s}:B{m_e})", f"=Oc_Vit_Tan_Tru_Dong_Co_Khi!E{m_tot}",
         f'=SUMIF(Oc_Vit_Tan_Tru_Dong_Co_Khi!H{m_s}:H{m_e},"Đã có sẵn",Oc_Vit_Tan_Tru_Dong_Co_Khi!E{m_s}:E{m_e})',
         f"=Oc_Vit_Tan_Tru_Dong_Co_Khi!G{m_tot}", "Số lượng đo khớp 100% file CAD V09 mới nhất"],
    ]
    ws_sum.views.sheetView[0].showGridLines = True
    ws_sum.merge_cells("A1:H1")
    ws_sum["A1"] = "BẢNG TỔNG HỢP PART LIST & DỰ TOÁN NGÂN SÁCH — ROBOT LEO CÂY V09"
    ws_sum["A1"].font = FONT_TITLE
    ws_sum.row_dimensions[1].height = 30

    sum_headers = ["STT", "Hạng mục vật tư", "ĐVT", "Số dòng mục", "Tổng SL mua", "SL đã có sẵn", "Thành tiền cần mua (VNĐ)", "Ghi chú"]
    ws_sum.row_dimensions[3].height = 26
    for ci, h in enumerate(sum_headers, start=1):
        c = ws_sum.cell(row=3, column=ci, value=h)
        c.font = FONT_HDR; c.fill = FILL_HEADER; c.border = BORDER_ALL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for idx, row_vals in enumerate(sum_rows):
        r = 4 + idx
        ws_sum.row_dimensions[r].height = 26
        for ci, val in enumerate(row_vals, start=1):
            c = ws_sum.cell(row=r, column=ci, value=val)
            c.font = FONT_REG; c.border = BORDER_ALL
            if ci in (1, 3, 4, 5, 6):
                c.alignment = Alignment(horizontal="center", vertical="center")
            elif ci == 7:
                c.alignment = Alignment(horizontal="right", vertical="center")
                c.number_format = FMT_VND
            else:
                c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

    ws_sum.row_dimensions[7].height = 28
    ws_sum.cell(row=7, column=2, value="TỔNG CỘNG NGÂN SÁCH CẦN CHI (TẠM TÍNH)").font = FONT_BOLD
    ws_sum.cell(row=7, column=4, value="=SUM(D4:D6)").font = FONT_BOLD
    ws_sum.cell(row=7, column=5, value="=SUM(E4:E6)").font = FONT_BOLD
    ws_sum.cell(row=7, column=6, value="=SUM(F4:F6)").font = FONT_BOLD
    c_gt = ws_sum.cell(row=7, column=7, value="=SUM(G4:G6)")
    c_gt.font = Font(name=FONT_FAMILY, size=11, bold=True, color="991B1B")
    c_gt.number_format = FMT_VND
    for ci in range(1, 9):
        cell = ws_sum.cell(row=7, column=ci)
        cell.fill = FILL_TOTAL; cell.border = BORDER_ALL

    ws_sum.row_dimensions[8].height = 24
    ws_sum.cell(row=8, column=2, value="DỰ PHÒNG PHÁT SINH & PHÍ SHIP (~10%)").font = FONT_BOLD
    c_sh = ws_sum.cell(row=8, column=7, value="=ROUNDUP(G7*0.10,-3)")
    c_sh.font = FONT_BOLD; c_sh.number_format = FMT_VND
    for ci in range(1, 9):
        ws_sum.cell(row=8, column=ci).border = BORDER_ALL

    ws_sum.row_dimensions[9].height = 28
    ws_sum.cell(row=9, column=2, value="TỔNG DỰ TOÁN SAU DỰ PHÒNG").font = FONT_BOLD
    c_fn = ws_sum.cell(row=9, column=7, value="=G7+G8")
    c_fn.font = Font(name=FONT_FAMILY, size=11, bold=True, color="065F46")
    c_fn.number_format = FMT_VND
    for ci in range(1, 9):
        cell = ws_sum.cell(row=9, column=ci)
        cell.fill = FILL_HAVE; cell.border = BORDER_ALL

    for ci, w in enumerate([6, 48, 8, 13, 14, 14, 24, 44], start=1):
        ws_sum.column_dimensions[get_column_letter(ci)].width = w
    ws_sum.freeze_panes = "A4"

    wb.save(XLSX_PATH)
    print("SAVED XLSX:", XLSX_PATH)

    # ==========================================================================
    # EXPORT MARKDOWN PART LIST
    # ==========================================================================
    md = [
        "# Part List Đầy Đủ — Robot Leo Cây Mềm V09",
        "",
        "File bảng tính Excel có công thức động đi kèm: [BOM_Robot_Leo_Cay_V09.xlsx](./BOM_Robot_Leo_Cay_V09.xlsx)",
        "",
        "## 1. Linh kiện điện tử & Mạch công suất",
        "",
        "| STT | Tên linh kiện | SL dùng | SL mua | Trạng thái | Ghi chú lắp đặt |",
        "| :-: | :--- | :-: | :-: | :-: | :--- |",
    ]
    for i, (n, u, q1, q2, _p, st, note) in enumerate(elec_items, 1):
        md.append(f"| {i} | **{n}** | {q1} {u} | {q2} {u} | {st} | {note} |")

    md += [
        "",
        "## 2. Rào cái, Rào đực, Domino KF128 (2.54 mm) & Dây điện",
        "",
        "| STT | Tên vật tư đầu nối / dây | SL dùng | SL mua | Quy cách & Vị trí |",
        "| :-: | :--- | :-: | :-: | :--- |",
    ]
    for i, (n, u, q1, q2, _p, _st, note) in enumerate(conn_items, 1):
        md.append(f"| {i} | **{n}** | {q1} {u} | {q2} {u} | {note} |")

    md += [
        "",
        "## 3. Ốc vít, Đai ốc (Tán), Trụ đồng & Phụ kiện cơ khí (Khớp 100% CAD V09)",
        "",
        "| STT | Quy cách vật tư | SL dùng đúng | SL mua (dư) | Vị trí trên Robot V09 |",
        "| :-: | :--- | :-: | :-: | :--- |",
    ]
    for i, (n, u, q1, q2, _p, _st, note) in enumerate(mech_items, 1):
        md.append(f"| {i} | **{n}** | {q1} {u} | {q2} {u} | {note} |")

    with open(MD_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("SAVED MD:", MD_PATH)


if __name__ == "__main__":
    build_excel()
