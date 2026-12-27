"""
generate_all_diagrams.py — Sinh 3 so do ky thuat 200-300 DPI cho Robot Leo Cay V09:
  1. 01_So_Do_Di_Day_Tong_The_V09.png   (So do di day tong the 3 tang + Domino KF128)
  2. 02_Ban_Do_Han_Perfboard_5x7_V09.png (Ban do han Perfboard 5x7 cm Top & Mirrored Bottom)
  3. 03_So_Do_Chan_Tung_Cum_V09.png      (So do chan chi tiet tung cum doc lap: Nguon 2S, ESP1, ESP2, DRV5 5V)
"""
import os
import shutil
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle

BASE_DIR = r"D:\Robot\ClimbingTreeRobot\V09_moi\Soft_Tree_Climbing_Robot_V09_GitHub"
OUT_DIR  = os.path.join(BASE_DIR, "hardware", "diagrams")
FE_ASSETS = os.path.join(BASE_DIR, "frontend", "assets")
DOC_ASSETS = os.path.join(BASE_DIR, "docs", "assets")
for d in (OUT_DIR, FE_ASSETS, DOC_ASSETS):
    os.makedirs(d, exist_ok=True)

BG      = "#F8FAFC"
BORDER  = "#CBD5E1"
DARK    = "#0F172A"
MUTED   = "#475569"
C_VBAT  = "#DC2626"   # 2S LiHV 7.4-8.7V Do
C_5V    = "#EA580C"   # 5V_REG Cam
C_3V3   = "#16A34A"   # 3.3V Logic/Encoder Xanh la
C_GND   = "#1E293B"   # GND Den
C_PWM   = "#2563EB"   # PWM Xanh duong
C_MOT   = "#92400E"   # Motor OUT1..4 Nau
C_ENC   = "#7C3AED"   # Encoder C1 Tim
C_ADC   = "#DB2777"   # VBAT ADC Hong
C_AUX   = "#0D9488"   # DRV5 Rung N20 & Van 5V Ngoc


def rbox(ax, x, y, w, h, fc="#FFFFFF", ec="#334155", lw=1.8, r=0.4, zorder=2, alpha=1.0):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                       facecolor=fc, edgecolor=ec, linewidth=lw, zorder=zorder, alpha=alpha)
    ax.add_patch(p)
    return p


def ortho_wire(ax, pts, color, lw=2.4, ls="-", zorder=3, label=None, lx=None, ly=None, lbg="#FFFFFF"):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, color=color, linewidth=lw, linestyle=ls, solid_capstyle="round",
            solid_joinstyle="round", zorder=zorder)
    ax.scatter([xs[0], xs[-1]], [ys[0], ys[-1]], s=18, color=color, zorder=zorder + 1)
    if label and lx is not None and ly is not None:
        ax.text(lx, ly, label, fontsize=7.5, fontweight="bold", color=color, ha="center", va="center",
                zorder=zorder + 2,
                bbox=dict(boxstyle="round,pad=0.18", facecolor=lbg, edgecolor=color, linewidth=0.7, alpha=0.96))


# ==============================================================================
# HINH 1: SO DO DI DAY TONG THE + DOMINO KF128 (2.54 mm)
# ==============================================================================
def build_full_wiring():
    fig, ax = plt.subplots(figsize=(19.2, 11.4), dpi=200, facecolor=BG)
    ax.set_xlim(0, 160)
    ax.set_ylim(0, 95)
    ax.axis("off")
    ax.set_aspect("equal")

    rbox(ax, 1.5, 88.2, 157.0, 5.4, fc="#0F172A", ec="#0F172A", r=0.8)
    ax.text(3.5, 91.7, "SO DO DI DAY TONG THE — ROBOT LEO CAY V09 (2x ESP32-S3 SUPER MINI + 5x DRV8833 + DOMINO KF128 2.54mm)",
            fontsize=13.5, fontweight="bold", color="#FFFFFF", va="center")
    ax.text(3.5, 89.4, "Pin Coddar 2S -> BMS HW-391 -> MTS-102 -> Mini-560 (5V) + SS14 -> 2x Perfboard 5x7cm | DRV1-4 chay VM_2S (<=6V RMS), DRV5 chay 5V_REG (N20 Rung + Van Khi)",
            fontsize=8.9, color="#94A3B8", va="center")

    rbox(ax, 1.5, 11.0, 31.5, 75.8, fc="#FFF7ED", ec="#FB923C", lw=1.6, r=0.8, zorder=1)
    rbox(ax, 2.5, 82.6, 29.5, 3.4, fc="#FFEDD5", ec="#FB923C", lw=1.0, r=0.4, zorder=2)
    ax.text(17.25, 84.3, "TANG 2: NGUON & PIN 2S\n(Pin Coddar + BMS HW-391 + MTS-102)", fontsize=8.0, fontweight="bold", color="#9A3412", ha="center", va="center", zorder=3)

    rbox(ax, 34.8, 11.0, 59.4, 75.8, fc="#EFF6FF", ec="#60A5FA", lw=1.6, r=0.8, zorder=1)
    rbox(ax, 35.8, 82.6, 57.4, 3.4, fc="#DBEAFE", ec="#60A5FA", lw=1.0, r=0.4, zorder=2)
    ax.text(64.5, 84.3, "BOARD TRAI (-X · PERFBOARD 5x7 cm)\nESP32 #1 (4 Motor Gap Ngon + Do Pin + Mini-560 + 5x Domino)", fontsize=8.1, fontweight="bold", color="#1E40AF", ha="center", va="center", zorder=3)

    rbox(ax, 96.0, 11.0, 62.5, 75.8, fc="#F0FDF4", ec="#4ADE80", lw=1.6, r=0.8, zorder=1)
    rbox(ax, 97.0, 82.6, 60.5, 3.4, fc="#DCFCE7", ec="#4ADE80", lw=1.0, r=0.4, zorder=2)
    ax.text(127.25, 84.3, "BOARD PHAI (+X · PERFBOARD 5x7 cm)\nESP32 #2 (4 Motor Xoay + Rung N20 + Van 5V + 7x Domino)", fontsize=8.1, fontweight="bold", color="#166534", ha="center", va="center", zorder=3)

    # TANG 2
    rbox(ax, 2.8, 62.0, 28.9, 19.2, fc="#FCE7F3", ec="#DB2777", lw=2.0, r=0.6)
    ax.text(17.25, 79.3, "PIN CODDAR LiHV 2S 850mAh 70C", fontsize=8.8, fontweight="bold", color="#9D174D", ha="center")
    ax.text(17.25, 77.0, "7.4V danh dinh / 8.7V day (XT30 + JST-XH)", fontsize=7.2, color=MUTED, ha="center")
    for yy, txt, col in [(73.2, "CELL+ / XT30+ [W01 · 18AWG Do]", C_VBAT),
                         (69.0, "JST-XH Giua BM [W03 · 24AWG Trang]", "#D97706"),
                         (64.8, "CELL- / XT30- [W02 · 18AWG Den]", C_GND)]:
        ax.text(3.8, yy, txt, fontsize=7.4, fontweight="bold", color=col, va="center")
        ax.scatter([29.8], [yy], s=28, color=col, zorder=5)

    rbox(ax, 2.8, 36.2, 28.9, 22.4, fc="#DCFCE7", ec="#15803D", lw=2.0, r=0.6)
    ax.text(17.25, 56.8, "MACH BAO VE BMS 2S HW-391 (20A)", fontsize=8.6, fontweight="bold", color="#14532D", ha="center")
    ax.text(17.25, 54.6, "Cat qua dong, qua sac, xa sau (<5.6V)", fontsize=7.1, color=MUTED, ha="center")
    for yy, txt, col in [(51.2, "B+ <- Pin+ [W01 · 18 AWG Do]", C_VBAT),
                         (47.9, "BM <- JST Giua [W03 · 24 AWG Trang]", "#D97706"),
                         (44.6, "B- <- Pin- [W02 · 18 AWG Den]", C_GND),
                         (41.2, "P+ -> Cong tac [W04 · 18 AWG Do]", C_VBAT),
                         (38.0, "P- -> Domino J_PWR [W06 · 18 AWG]", C_GND)]:
        ax.text(3.8, yy, txt, fontsize=7.3, fontweight="bold", color=col, va="center")

    ortho_wire(ax, [(29.8, 73.2), (31.9, 73.2), (31.9, 51.2), (30.5, 51.2)], C_VBAT, 2.6)
    ortho_wire(ax, [(29.8, 69.0), (31.2, 69.0), (31.2, 47.9), (30.5, 47.9)], "#D97706", 2.0)
    ortho_wire(ax, [(29.8, 64.8), (30.5, 64.8), (30.5, 44.6)], C_GND, 2.6)

    rbox(ax, 2.8, 22.2, 28.9, 11.2, fc="#FEF2F2", ec="#DC2626", lw=2.0, r=0.6)
    ax.text(17.25, 31.5, "CONG TAC CHINH MTS-102", fontsize=8.6, fontweight="bold", color="#991B1B", ha="center")
    ax.text(3.8, 28.1, "Chan giua (COM) <- BMS P+ [W04]", fontsize=7.3, fontweight="bold", color=C_VBAT)
    ax.text(3.8, 24.7, "Chan ON -> Domino J_PWR+ [W05]", fontsize=7.3, fontweight="bold", color=C_VBAT)
    ortho_wire(ax, [(30.5, 41.2), (32.0, 41.2), (32.0, 28.1), (30.5, 28.1)], C_VBAT, 2.8)

    rbox(ax, 2.8, 12.6, 28.9, 7.6, fc="#FEF9C3", ec="#CA8A04", lw=1.4, r=0.5)
    ax.text(17.25, 18.4, "QUY TAC AN TOAN NGUON", fontsize=8.1, fontweight="bold", color="#854D0E", ha="center")
    ax.text(17.25, 16.1, "1. Tat MTS-102 khi cam USB nap code!", fontsize=7.3, color="#713F12", ha="center")
    ax.text(17.25, 14.0, "2. KHONG noi chung 3V3 ESP1 <-> ESP2!", fontsize=7.3, fontweight="bold", color="#991B1B", ha="center")

    # BOARD TRAI
    rbox(ax, 36.2, 68.5, 27.6, 12.8, fc="#FFFFFF", ec="#64748B", lw=1.5, r=0.6)
    ax.text(50.0, 79.4, "J_PWR (2P) + BAO VE + DO PIN", fontsize=8.2, fontweight="bold", color=DARK, ha="center")
    ax.text(37.1, 76.4, "SS14 #1: 5V_REG -> 5V ESP1 [W09]", fontsize=7.0, fontweight="bold", color=C_5V)
    ax.text(37.1, 73.5, "Chia ap: VBAT_SW-[100k]-+-[33k]-GND", fontsize=7.0, fontweight="bold", color=C_ADC)
    ax.text(37.1, 70.6, "-> GPIO1 [W10] (8.7V -> 2.16V < 3.3V)", fontsize=7.0, color=MUTED)

    rbox(ax, 65.8, 68.5, 26.8, 12.8, fc="#FFF7ED", ec="#EA580C", lw=1.8, r=0.6)
    ax.text(79.2, 79.4, "MINI-560 5V (Rao duc 2.54mm)", fontsize=8.4, fontweight="bold", color="#9A3412", ha="center")
    ax.text(66.8, 76.4, "IN+ <- VM_2S (Domino J_PWR+)", fontsize=7.3, fontweight="bold", color=C_VBAT)
    ax.text(66.8, 73.5, "IN- / OUT- <-> GND chung", fontsize=7.3, fontweight="bold", color=C_GND)
    ax.text(66.8, 70.6, "OUT+ -> 5V_REG [W07] + 220uF + 100nF", fontsize=7.2, fontweight="bold", color=C_5V)

    ortho_wire(ax, [(30.5, 24.7), (33.7, 24.7), (33.7, 65.8), (98.0, 65.8)], C_VBAT, 3.0,
               label="VM_2S / VBAT_SW (7.4-8.7V · 20AWG Do · qua Domino J_LINK_L <-> J_LINK_R)", lx=63.2, ly=65.8)
    ortho_wire(ax, [(65.8, 76.4), (64.8, 76.4), (64.8, 65.8)], C_VBAT, 2.2)
    ortho_wire(ax, [(37.5, 65.8), (37.5, 68.5)], C_ADC, 1.8)

    ortho_wire(ax, [(92.6, 70.6), (94.8, 70.6), (94.8, 63.0), (98.0, 63.0)], C_5V, 2.5)
    ortho_wire(ax, [(94.8, 63.0), (63.4, 63.0), (63.4, 76.4), (62.8, 76.4)], C_5V, 2.0,
               label="5V_REG [W08 · 22AWG Cam] -> SS14 ESP1/2 & DRV5", lx=78.5, ly=63.0)

    ortho_wire(ax, [(30.5, 38.0), (33.0, 38.0), (33.0, 13.5), (156.5, 13.5)], C_GND, 3.0,
               label="GND SAO HE THONG [W06 · 18/20 AWG Den] — Domino J_PWR-, J_LINK, 2x ESP, 5x DRV, 8x Enc", lx=91.0, ly=13.5)

    rbox(ax, 36.2, 23.2, 25.4, 37.2, fc="#DBEAFE", ec="#1D4ED8", lw=2.2, r=0.7)
    ax.text(48.9, 58.6, "ESP32-S3 SUPER MINI #1", fontsize=8.8, fontweight="bold", color="#1E3A8A", ha="center")
    ax.text(48.9, 56.5, "(Cam tren 2x Rao cai 1x9P)", fontsize=7.2, color=MUTED, ha="center")
    esp1_pins = [
        ("5V  <- sau SS14 #1", C_5V,   "TX43: De trong (NC)", MUTED),
        ("GND <- GND chung",   C_GND,  "RX44: Enc Fold_RR", C_ENC),
        ("3V3 -> 4 Enc Fold",  C_3V3,  "IO1 : ADC VBAT (2.16V)", C_ADC),
        ("IO8 : DRV2 IN1(RL)", C_PWM,  "IO2 : Enc Fold_FL", C_ENC),
        ("IO9 : DRV2 IN2(RL)", C_PWM,  "IO3 : nSLEEP DRV1,2", "#0284C7"),
        ("IO10: DRV2 IN3(RR)", C_PWM,  "IO4 : DRV1 IN1(FL)", C_PWM),
        ("IO11: DRV2 IN4(RR)", C_PWM,  "IO5 : DRV1 IN2(FL)", C_PWM),
        ("IO12: Enc Fold_FR",  C_ENC,  "IO6 : DRV1 IN3(FR)", C_PWM),
        ("IO13: Enc Fold_RL",  C_ENC,  "IO7 : DRV1 IN4(FR)", C_PWM),
    ]
    for i, (rt, rc, lt, lc) in enumerate(esp1_pins):
        yy = 53.3 - i * 3.25
        ax.text(36.9, yy, lt, fontsize=7.0, fontweight="bold", color=lc, va="center", ha="left")
        ax.text(60.9, yy, rt, fontsize=7.0, fontweight="bold", color=rc, va="center", ha="right")
    ax.plot([48.8, 48.8], [25.8, 54.5], color="#93C5FD", lw=0.9, ls=":")

    for y0, title, l1, l2, l3, l4 in [
        (43.4, "DRV8833 #1 (2x Rao cai 1x6P · VM_2S)", "PWM: IO4,5 (FL) & IO6,7 (FR) [W12]",
         "VCC=VM_2S | EEP=IO3 (10k->GND)", "Domino J_M5(FL) & J_M6(FR) 2P 2.54mm", "Rao 3P Enc: 3V3, GND, IO2 / IO12"),
        (23.2, "DRV8833 #2 (2x Rao cai 1x6P · VM_2S)", "PWM: IO8,9 (RL) & IO10,11 (RR) [W13]",
         "VCC=VM_2S | EEP=IO3 (10k->GND)", "Domino J_M7(RL) & J_M8(RR) 2P 2.54mm", "Rao 3P Enc: 3V3, GND, IO13 / RX44"),
    ]:
        rbox(ax, 65.8, y0, 26.8, 17.0, fc="#F3E8FF", ec="#7E22CE", lw=1.8, r=0.6)
        ax.text(79.2, y0+15.1, title, fontsize=7.6, fontweight="bold", color="#581C87", ha="center")
        ax.text(66.7, y0+12.0, l1, fontsize=7.0, fontweight="bold", color=C_PWM)
        ax.text(66.7, y0+9.2,  l2, fontsize=6.9, fontweight="bold", color=C_VBAT)
        ax.text(66.7, y0+6.0,  l3, fontsize=6.9, fontweight="bold", color=C_MOT)
        ax.text(66.7, y0+2.8,  l4, fontsize=6.8, fontweight="bold", color=C_ENC)
        ortho_wire(ax, [(61.6, y0+12.0), (65.8, y0+12.0)], C_PWM, 2.2)
        ortho_wire(ax, [(64.8, 65.8), (64.8, y0+9.2), (65.8, y0+9.2)], C_VBAT, 2.0)

    ortho_wire(ax, [(48.9, 23.2), (48.9, 13.5)], C_GND, 2.2)
    ax.text(50.2, 18.2, "Encoder VCC = 3.3V ESP1\n(Rao duc 3P x4 bo)", fontsize=7.1, fontweight="bold", color=C_3V3,
            bbox=dict(boxstyle="round,pad=0.22", fc="#DCFCE7", ec=C_3V3, lw=0.8))

    # BOARD PHAI
    rbox(ax, 97.6, 68.5, 59.4, 12.8, fc="#FFFFFF", ec="#64748B", lw=1.5, r=0.6)
    ax.text(127.3, 79.4, "DOMINO J_LINK_R (3P: GND | 5V_REG | VM_2S) & TU LOC", fontsize=8.4, fontweight="bold", color=DARK, ha="center")
    ax.text(98.8, 76.4, "VM_2S (20AWG Do) -> DRV3 & DRV4 (+ 220uF 16V + 2x 100nF)", fontsize=7.3, fontweight="bold", color=C_VBAT)
    ax.text(98.8, 73.5, "5V_REG (22AWG Cam) -> DRV5 VCC (+ 220uF + 100nF) & qua SS14 #2 -> 5V ESP2", fontsize=7.3, fontweight="bold", color=C_5V)
    ax.text(98.8, 70.6, "GND (18/20AWG Den) -> Diem sao Board Phai (ESP2, DRV3/4/5, 4 Encoders Swing)", fontsize=7.3, fontweight="bold", color=C_GND)

    rbox(ax, 97.6, 23.2, 25.4, 37.2, fc="#DCFCE7", ec="#15803D", lw=2.2, r=0.7)
    ax.text(110.3, 58.6, "ESP32-S3 SUPER MINI #2", fontsize=8.8, fontweight="bold", color="#14532D", ha="center")
    ax.text(110.3, 56.5, "(Cam tren 2x Rao cai 1x9P)", fontsize=7.2, color=MUTED, ha="center")
    esp2_pins = [
        ("5V  <- sau SS14 #2", C_5V,   "TX43: De trong (NC)", MUTED),
        ("GND <- GND chung",   C_GND,  "RX44: Enc Swing_RR", C_ENC),
        ("3V3 -> 4 Enc Swing", C_3V3,  "IO1 : Enc Swing_FL", C_ENC),
        ("IO8 : DRV4 IN1(RL)", C_PWM,  "IO2 : DRV5 IN1 (N20)", C_AUX),
        ("IO9 : DRV4 IN2(RL)", C_PWM,  "IO3 : DRV5 IN3 (Van)", C_AUX),
        ("IO10: DRV4 IN3(RR)", C_PWM,  "IO4 : DRV3 IN1(FL)", C_PWM),
        ("IO11: DRV4 IN4(RR)", C_PWM,  "IO5 : DRV3 IN2(FL)", C_PWM),
        ("IO12: Enc Swing_FR", C_ENC,  "IO6 : DRV3 IN3(FR)", C_PWM),
        ("IO13: Enc Swing_RL", C_ENC,  "IO7 : DRV3 IN4(FR)", C_PWM),
    ]
    for i, (rt, rc, lt, lc) in enumerate(esp2_pins):
        yy = 53.3 - i * 3.25
        ax.text(98.3, yy, lt, fontsize=7.0, fontweight="bold", color=lc, va="center", ha="left")
        ax.text(122.3, yy, rt, fontsize=7.0, fontweight="bold", color=rc, va="center", ha="right")
    ax.plot([110.2, 110.2], [25.8, 54.5], color="#86EFAC", lw=0.9, ls=":")

    right_drvs = [
        (46.8, 13.6, "#F3E8FF", "#7E22CE", C_VBAT, "DRV8833 #3 (2x Rao cai 1x6P · VM_2S)",
         "PWM: IO4,5 (FL) & IO6,7 (FR) | EEP->10k->3V3",
         "Domino J_M1(FL) & J_M2(FR) 2P 2.54mm",
         "Rao 3P Enc: 3V3, GND, IO1 / IO12"),
        (31.6, 13.6, "#F3E8FF", "#7E22CE", C_VBAT, "DRV8833 #4 (2x Rao cai 1x6P · VM_2S)",
         "PWM: IO8,9 (RL) & IO10,11 (RR) | EEP->10k->3V3",
         "Domino J_M3(RL) & J_M4(RR) 2P 2.54mm",
         "Rao 3P Enc: 3V3, GND, IO13 / RX44"),
        (16.4, 13.6, "#CCFBF1", "#0F766E", C_5V,   "DRV8833 #5 (CHAY NGUON 5V_REG!)",
         "IN1=IO2 (N20) | IN2=GND | IN3=IO3 (Van) | IN4=GND",
         "Domino J_VIB 2P -> Motor Rung N20 (Tang 2)",
         "Domino J_VALVE 2P -> Van Khi / Bom 5V (Tang 3)"),
    ]
    for y0, hh, fc, ec, vcol, title, l1, l2, l3 in right_drvs:
        rbox(ax, 127.0, y0, 30.0, hh, fc=fc, ec=ec, lw=1.8, r=0.6)
        ax.text(142.0, y0+hh-2.0, title, fontsize=7.5, fontweight="bold", color=ec, ha="center")
        ax.text(127.9, y0+hh-4.7, l1, fontsize=6.8, fontweight="bold", color=C_PWM if vcol==C_VBAT else C_AUX)
        ax.text(127.9, y0+hh-7.6, l2, fontsize=6.8, fontweight="bold", color=C_MOT if vcol==C_VBAT else "#0F766E")
        ax.text(127.9, y0+hh-10.5, l3, fontsize=6.8, fontweight="bold", color=C_ENC if vcol==C_VBAT else "#115E59")
        ortho_wire(ax, [(123.0, y0+hh-4.7), (127.0, y0+hh-4.7)], C_PWM if vcol==C_VBAT else C_AUX, 2.2)

    ortho_wire(ax, [(110.3, 23.2), (110.3, 13.5)], C_GND, 2.2)
    ax.text(111.5, 18.2, "EEP (nSLEEP DRV3-5) -> 10k -> 3V3\nGPIO3 (Van) -> 10k -> GND", fontsize=6.9, fontweight="bold", color="#166534",
            bbox=dict(boxstyle="round,pad=0.22", fc="#DCFCE7", ec="#16A34A", lw=0.8))

    rbox(ax, 1.5, 1.6, 157.0, 8.0, fc="#FFFFFF", ec=BORDER, lw=1.4, r=0.6)
    ax.text(3.2, 7.6, "CHU THICH MAU DAY & DAU NOI KF128 (2.54 mm):", fontsize=8.6, fontweight="bold", color=DARK)
    for xx, cc, txt in [
        (3.2,  C_VBAT, "VBAT_SW / VM_2S (7.4-8.7V): 18-20 AWG Do"),
        (36.0, C_5V,   "5V_REG (Mini-560 -> SS14 & DRV5): 22 AWG Cam"),
        (71.5, C_3V3,  "3.3V Logic & Nguon Encoder: 26 AWG Xanh la"),
        (106.0,C_GND,  "GND Chung Diem Sao: 18-20 AWG Den"),
        (134.5,C_PWM,  "PWM IN1..4: 26-28 AWG Xanh duong"),
    ]:
        ax.plot([xx, xx+2.6], [5.1, 5.1], color=cc, lw=3.2, solid_capstyle="round")
        ax.text(xx+3.2, 5.1, txt, fontsize=7.4, fontweight="bold", color=cc, va="center")
    for xx, cc, txt in [
        (3.2,  C_MOT, "Day Motor qua Domino 2P (GA12): 24-26 AWG Nau"),
        (36.0, C_ENC, "Xung Encoder C1 (Rao 3P): 26-28 AWG Tim"),
        (71.5, C_AUX, "DRV5 Domino J_VIB & J_VALVE: 24 AWG Ngoc"),
        (106.0,C_ADC, "Do ap VBAT (ADC1): 26 AWG Hong"),
    ]:
        ax.plot([xx, xx+2.6], [2.8, 2.8], color=cc, lw=3.2, solid_capstyle="round")
        ax.text(xx+3.2, 2.8, txt, fontsize=7.4, fontweight="bold", color=cc, va="center")

    out_p = os.path.join(OUT_DIR, "01_So_Do_Di_Day_Tong_The_V09.png")
    plt.tight_layout(pad=0.3)
    plt.savefig(out_p, dpi=200, facecolor=BG)
    plt.close(fig)
    print("SAVED:", out_p)


# ==============================================================================
# HINH 2: BAN DO HAN PERFBOARD 5x7 cm (TOP VIEW + MIRRORED BOTTOM VIEW)
# ==============================================================================
def build_perfboard_map():
    fig, axes = plt.subplots(2, 2, figsize=(18.4, 11.6), dpi=200, facecolor=BG)
    fig.suptitle("BAN DO HAN PERFBOARD 5x7 cm (18x24 LO, 2.54mm) — RAO CAI + RAO DUC + DOMINO KF128 (MAT TREN & MAT DAY LAT GUONG)",
                 fontsize=12.8, fontweight="bold", color=DARK, y=0.985)

    COLS, ROWS = 18, 24

    def px(c, mirror=False):
        return (COLS - 1 - c) if mirror else c

    def setup_board(ax, title, mirror=False):
        ax.set_xlim(-1.8, COLS + 0.6)
        ax.set_ylim(ROWS + 1.1, -0.7)
        ax.set_aspect("equal")
        ax.set_title(title, fontsize=9.8, fontweight="bold", color=DARK, pad=6)
        ax.axis("off")
        rbox(ax, -0.65, 0.35, COLS + 0.3, ROWS + 0.3,
             fc="#14532D" if not mirror else "#1E293B",
             ec="#064E3B" if not mirror else "#475569", lw=2.0, r=0.4, zorder=1)
        for c in range(COLS):
            cx = px(c, mirror)
            ax.text(cx, 0.0, chr(ord("A") + c), fontsize=6.8, fontweight="bold", color="#334155", ha="center", va="bottom")
            for r in range(1, ROWS + 1):
                ax.add_patch(Circle((cx, r), 0.23, facecolor="#FCD34D" if not mirror else "#CBD5E1",
                                    edgecolor="#92400E" if not mirror else "#475569", lw=0.4, zorder=2))
                ax.add_patch(Circle((cx, r), 0.08, facecolor="#0F172A", zorder=3))
        for r in range(1, ROWS + 1):
            ax.text(-1.05, r, str(r), fontsize=6.8, fontweight="bold", color="#334155", ha="right", va="center")

    def mod_box(ax, c0, r0, cw, rh, title, sub, fc, ec, mirror=False, alpha=0.88, ghost=False):
        x0 = (px(c0 + cw, mirror) if mirror else c0) - 0.38
        w = cw + 0.76
        rbox(ax, x0, r0 - 0.38, w, rh + 0.76, fc=fc, ec=ec,
             lw=1.5 if not ghost else 1.2, r=0.25, zorder=4, alpha=alpha if not ghost else 0.16)
        cx, cy = x0 + w / 2.0, r0 + rh / 2.0
        if not ghost:
            ax.text(cx, cy - (0.52 if sub else 0.0), title, fontsize=7.4, fontweight="bold", color=DARK, ha="center", va="center", zorder=6)
            if sub:
                ax.text(cx, cy + 0.68, sub, fontsize=5.9, color="#1E293B", ha="center", va="center", zorder=6)
        else:
            ax.text(x0 + 0.35, r0 + 0.1, title, fontsize=6.2, fontweight="bold", color="#CBD5E1", ha="left", va="top", zorder=4)

    def passive(ax, c1, r1, c2, r2, lbl, col, mirror=False):
        x1, x2 = px(c1, mirror), px(c2, mirror)
        ax.plot([x1, x2], [r1, r2], color=col, lw=3.0, solid_capstyle="round", zorder=6)
        ax.scatter([x1, x2], [r1, r2], s=22, color="#FFFFFF", edgecolor=col, lw=1.0, zorder=7)
        if not mirror and lbl:
            ax.text(0.5*(x1+x2), min(r1, r2) - 0.38, lbl, fontsize=5.5, fontweight="bold",
                    color="#FEF08A", ha="center", va="bottom", zorder=8)

    def trace(ax, pts_cr, color, lw=2.3, mirror=False):
        xs = [px(c, mirror) for c, r in pts_cr]
        ys = [r for c, r in pts_cr]
        ax.plot(xs, ys, color=color, lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=5)
        ax.scatter(xs, ys, s=22, color=color, edgecolor="#FFFFFF", linewidth=0.5, zorder=6)

    left_traces = [
        ([(1, 12), (2, 12), (1, 14), (1, 15)], C_VBAT),
        ([(2, 12), (9, 15)], C_VBAT),
        ([(2, 12), (10, 4)], C_VBAT),
        ([(16, 4), (13, 11), (11, 2), (9, 2), (7, 2)], C_5V),
        ([(7, 3), (8, 3), (10, 9), (16, 9), (14, 11), (7, 13), (2, 14), (2, 15), (10, 15)], C_GND),
        ([(7, 4), (8, 4)], C_3V3),
        ([(4, 12), (1, 4)], C_ADC),
        ([(1, 6), (7, 14), (6, 15)], "#0284C7"),
        ([(1, 7), (3, 15)], C_PWM), ([(1, 8), (4, 15)], C_PWM), ([(1, 9), (5, 15)], C_PWM), ([(1, 10), (6, 15)], C_PWM),
        ([(7, 5), (11, 15)], C_PWM), ([(7, 6), (12, 15)], C_PWM), ([(7, 7), (13, 15)], C_PWM), ([(7, 8), (14, 15)], C_PWM),
    ]

    for col_idx, mirror in ((0, False), (1, True)):
        ax = axes[0, col_idx]
        lbl = "(a) BOARD TRAI (-X) — MAT LINH KIEN (TOP VIEW)" if not mirror else "(b) BOARD TRAI (-X) — MAT HAN DAY (LAT GUONG NGANG)"
        setup_board(ax, lbl, mirror=mirror)
        mod_box(ax, 1, 2, 6, 8, "ESP32-S3 #1", "2x Rao cai 1x9P\nUSB Row 1 | 5V=H2", "#DBEAFE", "#2563EB", mirror, ghost=mirror)
        mod_box(ax, 10, 4, 6, 5, "MINI-560 5V", "4x Rao duc 2.54\nIN+:K4 | OUT+:Q4", "#FFEDD5", "#EA580C", mirror, ghost=mirror)
        mod_box(ax, 1, 15, 5, 5, "DRV8833 #1", "2x Rao cai 1x6P\nFL(OUT1/2) FR(3/4)", "#F3E8FF", "#9333EA", mirror, ghost=mirror)
        mod_box(ax, 9, 15, 5, 5, "DRV8833 #2", "2x Rao cai 1x6P\nRL(OUT1/2) RR(3/4)", "#F3E8FF", "#9333EA", mirror, ghost=mirror)
        mod_box(ax, 9, 2, 2, 0.2, "SS14", "", "#FEF3C7", "#D97706", mirror, ghost=mirror)
        mod_box(ax, 15, 1, 2, 1.8, "J_LINK_L", "Domino 3P", "#FEE2E2", "#DC2626", mirror, ghost=mirror)
        mod_box(ax, 1, 22.0, 7, 1.5, "4x DOMINO 2P (J_M5..8)", "FL± FR± RL± RR±", "#FEF2F2", "#92400E", mirror, ghost=mirror)
        mod_box(ax, 10, 22.0, 7, 1.5, "4x RAO 3P + J_PWR", "Enc 3V3 + Nguon", "#ECFDF5", "#047857", mirror, ghost=mirror)
        if not mirror:
            passive(ax, 2, 12, 3, 12, "220uF_VM", "#FACC15", mirror)
            passive(ax, 13, 11, 14, 11, "220uF_5V", "#FACC15", mirror)
            passive(ax, 8, 3, 8, 4, "100n", "#38BDF8", mirror)
            passive(ax, 1, 14, 2, 14, "100n", "#38BDF8", mirror)
            passive(ax, 9, 14, 10, 14, "100n", "#38BDF8", mirror)
            passive(ax, 1, 13, 4, 13, "100k", "#FB7185", mirror)
            passive(ax, 5, 13, 7, 13, "33k", "#FB7185", mirror)
            passive(ax, 6, 14, 7, 14, "10k", "#A78BFA", mirror)
            passive(ax, 14, 14, 15, 14, "10k", "#A78BFA", mirror)
        else:
            for pts, col in left_traces:
                trace(ax, pts, col, lw=2.3, mirror=True)
            ax.text(px(8.5, True), 12.2, "Duong dam (Do/Cam/Den) di day 20-22 AWG; tin hieu 26-28 AWG!",
                    fontsize=6.4, fontweight="bold", color="#F8FAFC", ha="center", va="center", zorder=8,
                    bbox=dict(boxstyle="round,pad=0.22", fc="#0F172A", ec="#94A3B8", alpha=0.90))

    right_traces = [
        ([(16, 2), (10, 4), (13, 11), (11, 2), (9, 2), (7, 2)], C_5V),
        ([(16, 3), (15, 13), (9, 15), (1, 15)], C_VBAT),
        ([(16, 1), (10, 9), (7, 3), (8, 3), (2, 14), (2, 15), (10, 15)], C_GND),
        ([(7, 4), (8, 4)], C_3V3),
        ([(1, 5), (12, 4)], C_AUX),
        ([(1, 6), (14, 4)], C_AUX),
        ([(1, 7), (3, 15)], C_PWM), ([(1, 8), (4, 15)], C_PWM), ([(1, 9), (5, 15)], C_PWM), ([(1, 10), (6, 15)], C_PWM),
        ([(7, 5), (11, 15)], C_PWM), ([(7, 6), (12, 15)], C_PWM), ([(7, 7), (13, 15)], C_PWM), ([(7, 8), (14, 15)], C_PWM),
    ]

    for col_idx, mirror in ((0, False), (1, True)):
        ax = axes[1, col_idx]
        lbl = "(c) BOARD PHAI (+X) — MAT LINH KIEN (TOP VIEW)" if not mirror else "(d) BOARD PHAI (+X) — MAT HAN DAY (LAT GUONG NGANG)"
        setup_board(ax, lbl, mirror=mirror)
        mod_box(ax, 1, 2, 6, 8, "ESP32-S3 #2", "2x Rao cai 1x9P\nUSB Row 1 | 5V=H2", "#DCFCE7", "#16A34A", mirror, ghost=mirror)
        mod_box(ax, 10, 4, 5, 5, "DRV8833 #5 (5V!)", "2x Rao cai 1x6P\nOUT1/2:N20 | 3/4:Van", "#CCFBF1", "#0F766E", mirror, ghost=mirror)
        mod_box(ax, 1, 15, 5, 5, "DRV8833 #3", "2x Rao cai 1x6P\nFL(OUT1/2) FR(3/4)", "#F3E8FF", "#9333EA", mirror, ghost=mirror)
        mod_box(ax, 9, 15, 5, 5, "DRV8833 #4", "2x Rao cai 1x6P\nRL(OUT1/2) RR(3/4)", "#F3E8FF", "#9333EA", mirror, ghost=mirror)
        mod_box(ax, 9, 2, 2, 0.2, "SS14", "", "#FEF3C7", "#D97706", mirror, ghost=mirror)
        mod_box(ax, 15, 1, 2, 2.2, "J_LINK_R", "Domino 3P", "#FEE2E2", "#DC2626", mirror, ghost=mirror)
        mod_box(ax, 1, 22.0, 7, 1.5, "4x DOMINO 2P (J_M1..4)", "Xoay FL, FR, RL, RR", "#FEF2F2", "#92400E", mirror, ghost=mirror)
        mod_box(ax, 10, 22.0, 7, 1.5, "J_VIB + J_VALVE + 4x 3P", "5V Tai & 3.3V Enc", "#ECFDF5", "#047857", mirror, ghost=mirror)
        if not mirror:
            passive(ax, 12, 11, 13, 11, "220uF_5V", "#FACC15", mirror)
            passive(ax, 15, 13, 16, 13, "220uF_VM", "#FACC15", mirror)
            passive(ax, 8, 3, 8, 4, "100n", "#38BDF8", mirror)
            passive(ax, 14, 11, 15, 11, "100n", "#38BDF8", mirror)
            passive(ax, 1, 14, 2, 14, "100n", "#38BDF8", mirror)
            passive(ax, 9, 14, 10, 14, "100n", "#38BDF8", mirror)
            passive(ax, 6, 14, 7, 14, "10k", "#A78BFA", mirror)
            passive(ax, 14, 14, 15, 14, "10k", "#A78BFA", mirror)
            passive(ax, 10, 12, 11, 12, "10k x2", "#A78BFA", mirror)
        else:
            for pts, col in right_traces:
                trace(ax, pts, col, lw=2.3, mirror=True)
            ax.text(px(8.5, True), 12.2, "LUU Y: DRV5 CHAY 5V_REG (Cam)! DRV3 & DRV4 CHAY VM_2S (Do)!",
                    fontsize=6.4, fontweight="bold", color="#FDE047", ha="center", va="center", zorder=8,
                    bbox=dict(boxstyle="round,pad=0.22", fc="#0F172A", ec="#EA580C", alpha=0.90))

    out_p = os.path.join(OUT_DIR, "02_Ban_Do_Han_Perfboard_5x7_V09.png")
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.savefig(out_p, dpi=200, facecolor=BG)
    plt.close(fig)
    print("SAVED:", out_p)


# ==============================================================================
# HINH 3: SO DO CHAN CHI TIET TUNG CUM (2x2 PANELS RO NET)
# ==============================================================================
def build_cluster_pinouts():
    fig, axes = plt.subplots(2, 2, figsize=(19.2, 12.0), dpi=200, facecolor=BG)
    fig.suptitle("SO DO CHAN CHI TIET TUNG CUM — ROBOT LEO CAY V09 (NGUON 2S · BOARD TRAI ESP1 · BOARD PHAI ESP2 · CUM TAI 5V DRV5)",
                 fontsize=13.0, fontweight="bold", color=DARK, y=0.985)

    def setup_panel(ax, title, subtitle, bg_col, border_col):
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 62)
        ax.axis("off")
        rbox(ax, 1.0, 1.0, 98.0, 60.0, fc=bg_col, ec=border_col, lw=2.0, r=1.2, zorder=1)
        rbox(ax, 2.5, 53.5, 95.0, 6.2, fc=border_col, ec=border_col, lw=1.0, r=0.8, zorder=2)
        ax.text(4.5, 57.5, title, fontsize=10.5, fontweight="bold", color="#FFFFFF", va="center", zorder=3)
        ax.text(4.5, 54.9, subtitle, fontsize=8.0, color="#E2E8F0", va="center", zorder=3)

    # --- PANEL 1: CUM 1 - NGUON 2S + BMS + MTS-102 + MINI-560 + CHIA AP ---
    ax1 = axes[0, 0]
    setup_panel(ax1, "CUM 1: NGUON PIN 2S, BMS HW-391, CONG TAC MTS-102 & HA AP 5V",
                "Tang 2 (tang_pin_nguon_V09) -> Domino J_PWR (2P) & J_LINK (3P)", "#FFF7ED", "#C2410C")

    c1_boxes = [
        (3.5, 31.5, 29.0, 19.5, "#FCE7F3", "#BE185D", "1. PIN CODDAR 2S 850mAh", [
            ("XT30 Đỏ (+)", "7.4–8.7V -> BMS B+", C_VBAT),
            ("XT30 Đen (−)", "0V -> BMS B−", C_GND),
            ("JST-XH Đỏ", "Cell 2+ (nối cùng B+)", C_VBAT),
            ("JST-XH Trắng", "Điểm giữa BM (~4.2V)", "#B45309"),
            ("JST-XH Đen", "Cell 1− (nối cùng B−)", C_GND),
        ]),
        (35.5, 31.5, 29.0, 19.5, "#DCFCE7", "#15803D", "2. BMS HW-391 2S (20A)", [
            ("Pad B+", "Nhận Pin XT30 (+)", C_VBAT),
            ("Pad BM", "Nhận JST dây giữa (4.2V)", "#B45309"),
            ("Pad B−", "Nhận Pin XT30 (−)", C_GND),
            ("Pad P+", "Ra chân giữa MTS-102", C_VBAT),
            ("Pad P−", "GND GỐC -> Domino J_PWR−", C_GND),
        ]),
        (67.5, 31.5, 29.0, 19.5, "#FEE2E2", "#B91C1C", "3. CONG TAC MTS-102 & SS14", [
            ("MTS P1", "Để trống (vị trí OFF)", MUTED),
            ("MTS P2", "Vào từ BMS P+", C_VBAT),
            ("MTS P3", "Ra VM_2S (J_PWR+)", C_VBAT),
            ("SS14", "5V_REG -> 5V ESP", C_5V),
            ("Chia áp", "100k/33k -> GPIO1", C_ADC),
        ]),
        (3.5, 4.0, 44.5, 24.0, "#FFEDD5", "#EA580C", "4. HA AP MINI-560 PRO 5V (Rao duc 2.54mm)", [
            ("IN+ (K4)", "Từ VM_2S (7.4–8.7V, sau công tắc)", C_VBAT),
            ("IN− (K9)", "Về điểm GND chung Board Trái", C_GND),
            ("OUT+ (Q4)", "Ra 5.0V_REG + Tụ 220µF + 100nF", C_5V),
            ("OUT− (Q9)", "Về điểm GND chung Board Trái", C_GND),
            ("Lưu ý kiểm tra", "Phải đo đúng 5.00V mới cắm ESP1 & ESP2!", "#991B1B"),
        ]),
        (51.0, 4.0, 45.5, 24.0, "#FFFFFF", "#334155", "5. DOMINO KF128 2.54mm LIEN THONG 2 BOARD", [
            ("J_PWR (2P Trái)", "Pin 1: VM_2S (Đỏ) | Pin 2: GND (Đen)", C_VBAT),
            ("J_LINK_L (3P Trái)", "Pin 1: GND | Pin 2: 5V_REG | Pin 3: VM_2S", C_5V),
            ("J_LINK_R (3P Phải)", "Pin 1: GND | Pin 2: 5V_REG | Pin 3: VM_2S", C_5V),
            ("Tụ lọc trên đường", "2× 220µF 16V (VM_2S & 5V) mỗi board", "#B45309"),
            ("Dây nối liên thông", "3 sợi 20/22 AWG đi dưới gầm giữa 2 cover", C_GND),
        ]),
    ]
    for bx, by, bw, bh, bfc, bec, btitle, rows in c1_boxes:
        rbox(ax1, bx, by, bw, bh, fc=bfc, ec=bec, lw=1.6, r=0.6, zorder=2)
        ax1.text(bx + bw/2, by + bh - 2.1, btitle, fontsize=7.9, fontweight="bold", color=bec, ha="center", zorder=3)
        for i, (k, v, col) in enumerate(rows):
            yy = by + bh - 5.3 - i * 3.15
            ax1.text(bx + 1.1, yy, f"• {k}:", fontsize=7.0, fontweight="bold", color=col, va="center", zorder=3)
            ax1.text(bx + bw - 1.0, yy, v, fontsize=6.7, color=DARK, va="center", ha="right", zorder=3)

    # --- PANEL 2: CUM 2 - BOARD TRAI (ESP1 + DRV1 + DRV2 + 4 ENCODER FOLD) ---
    ax2 = axes[0, 1]
    setup_panel(ax2, "CUM 2: BOARD TRAI (-X) — ESP32-S3 #1 + DRV8833 #1 & #2 + 4 ENCODER GAP",
                "ESP1_FINGERS · 2x Rao cai 1x9P + 4x Rao cai 1x6P + 4x Domino 2P + 4x Rao duc 3P", "#EFF6FF", "#1D4ED8")

    # ESP1 pinout table (trai & phai 9 chan)
    rbox(ax2, 3.0, 22.0, 44.0, 29.0, fc="#DBEAFE", ec="#1D4ED8", lw=1.8, r=0.6, zorder=2)
    ax2.text(25.0, 49.0, "ESP32-S3 SUPER MINI #1 (Cắm 2× Rào cái 1×9P)", fontsize=8.0, fontweight="bold", color="#1E3A8A", ha="center", zorder=3)
    esp1_left_rows = [
        ("5V  (H2)", "Sau SS14 #1 (4.7V)", C_5V),
        ("GND (H3)", "GND sao hệ thống", C_GND),
        ("3V3 (H4)", "Cấp 3.3V cho 4 Enc", C_3V3),
        ("IO8 (H5)", "DRV2 IN1 (Fold RL)", C_PWM),
        ("IO9 (H6)", "DRV2 IN2 (Fold RL)", C_PWM),
        ("IO10(H7)", "DRV2 IN3 (Fold RR)", C_PWM),
        ("IO11(H8)", "DRV2 IN4 (Fold RR)", C_PWM),
        ("IO12(H9)", "Enc C1 Fold FR", C_ENC),
        ("IO13(H10)","Enc C1 Fold RL", C_ENC),
    ]
    esp1_right_rows = [
        ("TX43(B2)", "Để trống (Boot log)", MUTED),
        ("RX44(B3)", "Enc C1 Fold RR", C_ENC),
        ("IO1 (B4)", "ADC Đo VBAT (100k/33k)", C_ADC),
        ("IO2 (B5)", "Enc C1 Fold FL", C_ENC),
        ("IO3 (B6)", "nSLEEP DRV1 & DRV2", "#0284C7"),
        ("IO4 (B7)", "DRV1 IN1 (Fold FL)", C_PWM),
        ("IO5 (B8)", "DRV1 IN2 (Fold FL)", C_PWM),
        ("IO6 (B9)", "DRV1 IN3 (Fold FR)", C_PWM),
        ("IO7 (B10)","DRV1 IN4 (Fold FR)", C_PWM),
    ]
    for i in range(9):
        yy = 45.8 - i * 2.55
        lk, lv, lc = esp1_right_rows[i]
        rk, rv, rc = esp1_left_rows[i]
        ax2.text(3.8, yy, f"{lk}: {lv}", fontsize=6.45, fontweight="bold", color=lc, va="center", zorder=3)
        ax2.text(46.2, yy, f"{rk}: {rv}", fontsize=6.45, fontweight="bold", color=rc, va="center", ha="right", zorder=3)
    ax2.plot([25.2, 25.2], [23.8, 47.0], color="#93C5FD", lw=1.0, ls=":")

    rbox(ax2, 49.5, 22.0, 47.5, 29.0, fc="#F3E8FF", ec="#7E22CE", lw=1.8, r=0.6, zorder=2)
    ax2.text(73.25, 49.0, "DRV8833 #1 & #2 -> 4 DOMINO 2P MOTOR GAP NGON", fontsize=7.9, fontweight="bold", color="#581C87", ha="center", zorder=3)
    drv12_rows = [
        ("DRV1 VCC / GND", "VM_2S (8.4V) + 220µF + 100nF | GND sao", C_VBAT),
        ("DRV1 EEP (nSLEEP)", "Nối GPIO3 + trở 10kΩ kéo xuống GND", "#0284C7"),
        ("DRV1 IN1..IN4", "GPIO4, GPIO5 (FL) | GPIO6, GPIO7 (FR)", C_PWM),
        ("Domino J_M5 (2P)", "DRV1 OUT1, OUT2 -> Motor GA12-5 (Fold FL)", C_MOT),
        ("Domino J_M6 (2P)", "DRV1 OUT3, OUT4 -> Motor GA12-6 (Fold FR)", C_MOT),
        ("DRV2 VCC / EEP", "VM_2S + 100nF | EEP nối GPIO3 + 10kΩ GND", C_VBAT),
        ("DRV2 IN1..IN4", "GPIO8, GPIO9 (RL) | GPIO10, GPIO11 (RR)", C_PWM),
        ("Domino J_M7 (2P)", "DRV2 OUT1, OUT2 -> Motor GA12-7 (Fold RL)", C_MOT),
        ("Domino J_M8 (2P)", "DRV2 OUT3, OUT4 -> Motor GA12-8 (Fold RR)", C_MOT),
    ]
    for i, (k, v, col) in enumerate(drv12_rows):
        yy = 45.8 - i * 2.55
        ax2.text(50.5, yy, f"• {k}:", fontsize=6.6, fontweight="bold", color=col, va="center", zorder=3)
        ax2.text(96.0, yy, v, fontsize=6.5, color=DARK, va="center", ha="right", zorder=3)

    rbox(ax2, 3.0, 3.8, 94.0, 15.8, fc="#ECFDF5", ec="#059669", lw=1.6, r=0.6, zorder=2)
    ax2.text(50.0, 17.5, "CUM HEADER 4x RAO DUC 3P ENCODER C1 — NGON GAP (CHI CAP 3.3V TU ESP1, TUYET DOI KHONG CAP 5V!)",
             fontsize=7.8, fontweight="bold", color="#065F46", ha="center", zorder=3)
    enc1_cols = [
        ("H_ENC5 (Fold FL)", "Pin1: 3V3_ESP1\nPin2: GND chung\nPin3: IO2 (ISR0)"),
        ("H_ENC6 (Fold FR)", "Pin1: 3V3_ESP1\nPin2: GND chung\nPin3: IO12 (ISR1)"),
        ("H_ENC7 (Fold RL)", "Pin1: 3V3_ESP1\nPin2: GND chung\nPin3: IO13 (ISR2)"),
        ("H_ENC8 (Fold RR)", "Pin1: 3V3_ESP1\nPin2: GND chung\nPin3: RX44 (ISR3)"),
    ]
    for idx, (ht, hb) in enumerate(enc1_cols):
        hx = 5.0 + idx * 23.0
        rbox(ax2, hx, 5.2, 21.0, 10.2, fc="#FFFFFF", ec="#10B981", lw=1.2, r=0.4, zorder=3)
        ax2.text(hx + 10.5, 13.7, ht, fontsize=7.2, fontweight="bold", color="#047857", ha="center", zorder=4)
        ax2.text(hx + 1.2, 9.2, hb, fontsize=6.6, color=DARK, va="center", zorder=4)

    # --- PANEL 3: CUM 3 - BOARD PHAI (ESP2 + DRV3 + DRV4 + 4 ENCODER SWING) ---
    ax3 = axes[1, 0]
    setup_panel(ax3, "CUM 3: BOARD PHAI (+X) — ESP32-S3 #2 + DRV8833 #3 & #4 + 4 ENCODER XOAY CHAN",
                "ESP2_SWING · 2x Rao cai 1x9P + 4x Rao cai 1x6P + 4x Domino 2P + 4x Rao duc 3P", "#F0FDF4", "#15803D")

    rbox(ax3, 3.0, 22.0, 44.0, 29.0, fc="#DCFCE7", ec="#15803D", lw=1.8, r=0.6, zorder=2)
    ax3.text(25.0, 49.0, "ESP32-S3 SUPER MINI #2 (Cắm 2× Rào cái 1×9P)", fontsize=8.0, fontweight="bold", color="#14532D", ha="center", zorder=3)
    esp2_left_rows = [
        ("5V  (H2)", "Sau SS14 #2 (4.7V)", C_5V),
        ("GND (H3)", "GND sao hệ thống", C_GND),
        ("3V3 (H4)", "Cấp 3.3V cho 4 Enc", C_3V3),
        ("IO8 (H5)", "DRV4 IN1 (Swing RL)", C_PWM),
        ("IO9 (H6)", "DRV4 IN2 (Swing RL)", C_PWM),
        ("IO10(H7)", "DRV4 IN3 (Swing RR)", C_PWM),
        ("IO11(H8)", "DRV4 IN4 (Swing RR)", C_PWM),
        ("IO12(H9)", "Enc C1 Swing FR", C_ENC),
        ("IO13(H10)","Enc C1 Swing RL", C_ENC),
    ]
    esp2_right_rows = [
        ("TX43(B2)", "Để trống (Boot log)", MUTED),
        ("RX44(B3)", "Enc C1 Swing RR", C_ENC),
        ("IO1 (B4)", "Enc C1 Swing FL", C_ENC),
        ("IO2 (B5)", "DRV5 IN1 (Rung N20)", C_AUX),
        ("IO3 (B6)", "DRV5 IN3 (Van 5V)", C_AUX),
        ("IO4 (B7)", "DRV3 IN1 (Swing FL)", C_PWM),
        ("IO5 (B8)", "DRV3 IN2 (Swing FL)", C_PWM),
        ("IO6 (B9)", "DRV3 IN3 (Swing FR)", C_PWM),
        ("IO7 (B10)","DRV3 IN4 (Swing FR)", C_PWM),
    ]
    for i in range(9):
        yy = 45.8 - i * 2.55
        lk, lv, lc = esp2_right_rows[i]
        rk, rv, rc = esp2_left_rows[i]
        ax3.text(3.8, yy, f"{lk}: {lv}", fontsize=6.45, fontweight="bold", color=lc, va="center", zorder=3)
        ax3.text(46.2, yy, f"{rk}: {rv}", fontsize=6.45, fontweight="bold", color=rc, va="center", ha="right", zorder=3)
    ax3.plot([25.2, 25.2], [23.8, 47.0], color="#86EFAC", lw=1.0, ls=":")

    rbox(ax3, 49.5, 22.0, 47.5, 29.0, fc="#F3E8FF", ec="#7E22CE", lw=1.8, r=0.6, zorder=2)
    ax3.text(73.25, 49.0, "DRV8833 #3 & #4 -> 4 DOMINO 2P MOTOR XOAY CHAN", fontsize=7.9, fontweight="bold", color="#581C87", ha="center", zorder=3)
    drv34_rows = [
        ("DRV3 VCC / GND", "VM_2S (8.4V) + 220µF + 100nF | GND sao", C_VBAT),
        ("DRV3 EEP (nSLEEP)", "Trở 10kΩ kéo lên 3V3_ESP2 (luôn bật)", C_3V3),
        ("DRV3 IN1..IN4", "GPIO4, GPIO5 (FL) | GPIO6, GPIO7 (FR)", C_PWM),
        ("Domino J_M1 (2P)", "DRV3 OUT1, OUT2 -> Motor GA12-1 (Swing FL)", C_MOT),
        ("Domino J_M2 (2P)", "DRV3 OUT3, OUT4 -> Motor GA12-2 (Swing FR)", C_MOT),
        ("DRV4 VCC / EEP", "VM_2S + 100nF | EEP trở 10kΩ lên 3V3_ESP2", C_VBAT),
        ("DRV4 IN1..IN4", "GPIO8, GPIO9 (RL) | GPIO10, GPIO11 (RR)", C_PWM),
        ("Domino J_M3 (2P)", "DRV4 OUT1, OUT2 -> Motor GA12-3 (Swing RL)", C_MOT),
        ("Domino J_M4 (2P)", "DRV4 OUT3, OUT4 -> Motor GA12-4 (Swing RR)", C_MOT),
    ]
    for i, (k, v, col) in enumerate(drv34_rows):
        yy = 45.8 - i * 2.55
        ax3.text(50.5, yy, f"• {k}:", fontsize=6.6, fontweight="bold", color=col, va="center", zorder=3)
        ax3.text(96.0, yy, v, fontsize=6.5, color=DARK, va="center", ha="right", zorder=3)

    rbox(ax3, 3.0, 3.8, 94.0, 15.8, fc="#ECFDF5", ec="#059669", lw=1.6, r=0.6, zorder=2)
    ax3.text(50.0, 17.5, "CUM HEADER 4x RAO DUC 3P ENCODER C1 — XOAY CHAN (CHI CAP 3.3V TU ESP2, TUYET DOI KHONG CAP 5V!)",
             fontsize=7.8, fontweight="bold", color="#065F46", ha="center", zorder=3)
    enc2_cols = [
        ("H_ENC1 (Swing FL)", "Pin1: 3V3_ESP2\nPin2: GND chung\nPin3: IO1 (ISR0)"),
        ("H_ENC2 (Swing FR)", "Pin1: 3V3_ESP2\nPin2: GND chung\nPin3: IO12 (ISR1)"),
        ("H_ENC3 (Swing RL)", "Pin1: 3V3_ESP2\nPin2: GND chung\nPin3: IO13 (ISR2)"),
        ("H_ENC4 (Swing RR)", "Pin1: 3V3_ESP2\nPin2: GND chung\nPin3: RX44 (ISR3)"),
    ]
    for idx, (ht, hb) in enumerate(enc2_cols):
        hx = 5.0 + idx * 23.0
        rbox(ax3, hx, 5.2, 21.0, 10.2, fc="#FFFFFF", ec="#10B981", lw=1.2, r=0.4, zorder=3)
        ax3.text(hx + 10.5, 13.7, ht, fontsize=7.2, fontweight="bold", color="#047857", ha="center", zorder=4)
        ax3.text(hx + 1.2, 9.2, hb, fontsize=6.6, color=DARK, va="center", zorder=4)

    # --- PANEL 4: CUM 4 - TAI PHU 5V (DRV8833 #5) + MOTOR RUNG N20 + VAN KHI 5V ---
    ax4 = axes[1, 1]
    setup_panel(ax4, "CUM 4: TAI PHU 5V (DRV8833 #5) — RUNG N20 & VAN KHI 5V",
                "BAT BUOC CAP NGUON 5V_REG CHO DRV5 VCC — TUYET DOI KHONG NOI VM_2S (8.4V)!", "#F0FDFA", "#0F766E")

    rbox(ax4, 3.5, 25.0, 45.0, 26.0, fc="#CCFBF1", ec="#0F766E", lw=1.8, r=0.6, zorder=2)
    ax4.text(26.0, 48.8, "SO DO CHAN DRV8833 #5 (2x Rao cai 1x6P)", fontsize=8.0, fontweight="bold", color="#115E59", ha="center", zorder=3)
    drv5_pins = [
        ("VCC", "Nối 5V_REG (5.0V) + 220µF + 100nF", C_5V),
        ("GND", "Nối GND sao Board Phải", C_GND),
        ("EEP (nSLEEP)", "Trở 10kΩ kéo lên 3V3_ESP2", C_3V3),
        ("IN1", "Từ ESP2 GPIO2 (PWM Rung N20)", C_AUX),
        ("IN2", "Nối cứng xuống GND (chạy 1 chiều)", C_GND),
        ("IN3", "Từ ESP2 GPIO3 (+10kΩ kéo xuống GND)", C_AUX),
        ("IN4", "Nối cứng xuống GND (chạy 1 chiều)", C_GND),
    ]
    for i, (k, v, col) in enumerate(drv5_pins):
        yy = 45.2 - i * 2.95
        ax4.text(4.7, yy, f"• {k}:", fontsize=7.0, fontweight="bold", color=col, va="center", zorder=3)
        ax4.text(47.3, yy, v, fontsize=6.8, color=DARK, va="center", ha="right", zorder=3)

    rbox(ax4, 51.0, 38.8, 45.5, 12.2, fc="#FFFFFF", ec="#0D9488", lw=1.6, r=0.6, zorder=2)
    ax4.text(73.75, 48.8, "DOMINO J_VIB (2P 2.54mm) -> MOTOR RUNG N20", fontsize=7.8, fontweight="bold", color="#0F766E", ha="center", zorder=3)
    ax4.text(52.3, 45.2, "• OUT1 (+) -> Dây Đỏ Motor Rung N20 (hộp nhựa Tầng 2)", fontsize=6.9, color=DARK)
    ax4.text(52.3, 42.1, "• OUT2 (−) -> Dây Đen Motor Rung N20 (chạy 5V PWM 0–100%)", fontsize=6.9, color=DARK)

    rbox(ax4, 51.0, 25.0, 45.5, 12.2, fc="#FFFFFF", ec="#0D9488", lw=1.6, r=0.6, zorder=2)
    ax4.text(73.75, 35.0, "DOMINO J_VALVE (2P 2.54mm) -> VAN KHI / BOM 5V", fontsize=7.8, fontweight="bold", color="#0F766E", ha="center", zorder=3)
    ax4.text(52.3, 31.4, "• OUT3 (+) -> Dây Đỏ Van điện từ / Bơm mini 5V (Tầng 3)", fontsize=6.9, color=DARK)
    ax4.text(52.3, 28.3, "• OUT4 (−) -> Dây Đen Van / Bơm (khuyến nghị bọc diode 1N5819/SS14)", fontsize=6.9, color=DARK)

    rbox(ax4, 3.5, 3.8, 93.0, 18.8, fc="#FEF3C7", ec="#D97706", lw=1.6, r=0.6, zorder=2)
    ax4.text(50.0, 20.3, "QUY TRINH DO NGUOI BAT BUOC TRUOC KHI CAM 2 BOARD ESP32-S3 VAO RAO CAI",
             fontsize=8.2, fontweight="bold", color="#92400E", ha="center", zorder=3)
    checks = [
        "1. RÚT CẢ 2 ESP32 & 5 DRV8833 RA NGOÀI rào cái trước khi đóng công tắc pin lần đầu!",
        "2. Dùng đồng hồ đo thông mạch: VM_2S <-> GND, 5V_REG <-> GND, 3V3 <-> GND đều KHÔNG chập.",
        "3. Bật MTS-102 -> đo ngay đầu ra Mini-560 = 5.00V ± 0.1V; sau SS14 (chân H2 trên rào ESP) = ~4.7V.",
        "4. Đo chân ADC GPIO1 (chân B4 rào ESP1) khi pin 8.4V -> đọc ~2.08V (bắt buộc < 3.30V).",
        "5. Tắt MTS-102 -> cắm 2 ESP32 (cổng USB hướng lên Row 1) & 5 DRV8833 -> kiểm tra đúng chiều chữ in trước khi cấp điện!",
    ]
    for i, line in enumerate(checks):
        ax4.text(5.2, 16.9 - i * 2.85, line, fontsize=6.95, fontweight="bold" if i in (0, 4) else "normal",
                 color="#78350F", va="center", zorder=3)

    out_p = os.path.join(OUT_DIR, "03_So_Do_Chan_Tung_Cum_V09.png")
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.savefig(out_p, dpi=200, facecolor=BG)
    plt.close(fig)
    print("SAVED:", out_p)


if __name__ == "__main__":
    build_full_wiring()
    build_perfboard_map()
    build_cluster_pinouts()
    for fn in (
        "01_So_Do_Di_Day_Tong_The_V09.png",
        "02_Ban_Do_Han_Perfboard_5x7_V09.png",
        "03_So_Do_Chan_Tung_Cum_V09.png",
    ):
        src = os.path.join(OUT_DIR, fn)
        shutil.copy2(src, os.path.join(FE_ASSETS, fn))
        shutil.copy2(src, os.path.join(DOC_ASSETS, fn))
        print("COPIED TO ASSETS:", fn)
