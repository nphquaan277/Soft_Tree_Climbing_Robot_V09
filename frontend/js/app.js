(() => {
  "use strict";

  const LS_WS_URL = "v09_fastapi_ws_url";
  const LS_MAC_1  = "v09_mac_esp1";
  const LS_MAC_2  = "v09_mac_esp2";

  const FOLD_CHANNELS = [
    { ch: 0, code: "FL", label: "Ngón Trước Trái (FL)", pins: "GPIO4/5 · Enc IO2" },
    { ch: 1, code: "FR", label: "Ngón Trước Phải (FR)", pins: "GPIO6/7 · Enc IO12" },
    { ch: 2, code: "RL", label: "Ngón Sau Trái (RL)",   pins: "GPIO8/9 · Enc IO13" },
    { ch: 3, code: "RR", label: "Ngón Sau Phải (RR)",   pins: "GPIO10/11 · Enc RX44" },
  ];

  const SWING_CHANNELS = [
    { ch: 0, code: "FL", label: "Xoay Chân Trước Trái (FL)", pins: "GPIO4/5 · Enc IO1" },
    { ch: 1, code: "FR", label: "Xoay Chân Trước Phải (FR)", pins: "GPIO6/7 · Enc IO12" },
    { ch: 2, code: "RL", label: "Xoay Chân Sau Trái (RL)",   pins: "GPIO8/9 · Enc IO13" },
    { ch: 3, code: "RR", label: "Xoay Chân Sau Phải (RR)",   pins: "GPIO10/11 · Enc RX44" },
  ];

  const state = {
    ws: null,
    devices: [],
    macEsp1: localStorage.getItem(LS_MAC_1) || "",
    macEsp2: localStorage.getItem(LS_MAC_2) || "",
    gaitTimer: null,
    gaitStep: 0,
  };

  const $ = (id) => document.getElementById(id);

  function normalizeMac(raw) {
    if (!raw) return "";
    const hex = String(raw).replace(/[^0-9a-fA-F]/g, "").toUpperCase();
    if (hex.length !== 12) return String(raw).trim().toUpperCase();
    return hex.match(/.{2}/g).join(":");
  }

  function detectDefaultWsUrl() {
    const saved = localStorage.getItem(LS_WS_URL);
    const { protocol, host, hostname } = window.location;
    if (protocol === "http:" || protocol === "https:") {
      if (!hostname.endsWith("github.io")) {
        $("hostOriginTag").textContent = "Cùng origin FastAPI";
        const wsProto = protocol === "https:" ? "wss:" : "ws:";
        return `${wsProto}//${host}/ws`;
      }
      $("hostOriginTag").textContent = "GitHub Pages";
    } else {
      $("hostOriginTag").textContent = "File tĩnh";
    }
    return saved || "wss://v09-climbing-robot-fastapi.onrender.com/ws";
  }

  function wsUrlToHttpBase(wsUrl) {
    try {
      const u = new URL(wsUrl.trim());
      const httpProto = u.protocol === "wss:" ? "https:" : "http:";
      return `${httpProto}//${u.host}`;
    } catch {
      return "";
    }
  }

  function logPacket(kind, text) {
    const box = $("packetLog");
    const line = document.createElement("div");
    line.className = `log-line log-${kind}`;
    const t = new Date().toLocaleTimeString("vi-VN", { hour12: false });
    line.textContent = `[${t}] ${text}`;
    box.prepend(line);
    while (box.children.length > 90) {
      box.removeChild(box.lastChild);
    }
  }

  function setWsUiState(connected) {
    const badge = $("wsBadge");
    const txt = $("wsStateText");
    if (connected) {
      badge.classList.add("connected");
      txt.textContent = "Đã kết nối FastAPI";
    } else {
      badge.classList.remove("connected");
      txt.textContent = "Mất kết nối";
    }
  }

  function connectWs() {
    const url = $("wsUrlInput").value.trim();
    if (!url) return;
    localStorage.setItem(LS_WS_URL, url);
    disconnectWs(true);

    logPacket("info", `Đang kết nối tới ${url} ...`);
    let sock;
    try {
      sock = new WebSocket(url);
    } catch (err) {
      logPacket("err", `URL WebSocket không hợp lệ: ${err.message}`);
      return;
    }
    state.ws = sock;

    sock.onopen = () => {
      setWsUiState(true);
      logPacket("info", "WebSocket đã mở -> gửi web_hello");
      sock.send(JSON.stringify({ type: "web_hello" }));
    };

    sock.onclose = (ev) => {
      setWsUiState(false);
      stopAutoClimb();
      logPacket("err", `WebSocket đã đóng (code=${ev.code})`);
    };

    sock.onerror = () => {
      logPacket("err", "Lỗi kết nối WebSocket (kiểm tra FastAPI đang chạy hoặc URL wss://)");
    };

    sock.onmessage = (ev) => {
      let msg;
      try {
        msg = JSON.parse(ev.data);
      } catch {
        return;
      }
      if (msg.type === "device_list") {
        handleDeviceList(msg.devices || []);
      } else if (msg.type === "telemetry") {
        handleTelemetry(msg);
      } else if (msg.type === "ack") {
        logPacket("rx", `ACK ${msg.cmd}: ${JSON.stringify(msg.results)}`);
      } else if (msg.type === "error") {
        logPacket("err", `SERVER ERROR: ${msg.error}`);
      }
    };
  }

  function disconnectWs(silent = false) {
    if (state.ws) {
      try {
        state.ws.onclose = null;
        state.ws.close();
      } catch {}
      state.ws = null;
    }
    setWsUiState(false);
    if (!silent) logPacket("info", "Đã ngắt kết nối thủ công.");
  }

  async function checkHealth() {
    const base = wsUrlToHttpBase($("wsUrlInput").value);
    if (!base) {
      $("healthStatus").textContent = "URL không hợp lệ.";
      return;
    }
    try {
      const t0 = performance.now();
      const resp = await fetch(`${base}/health`);
      const data = await resp.json();
      const dt = Math.round(performance.now() - t0);
      $("healthStatus").textContent =
        `FastAPI OK (${dt} ms) · ${data.onlineEsps} ESP online · VBAT=${data.latestVbat ?? "--"}V · uptime ${data.uptimeSec}s`;
    } catch (err) {
      $("healthStatus").textContent = `Không gọi được ${base}/health (${err.message})`;
    }
  }

  function sendCommand(targetMac, payload) {
    const mac = normalizeMac(targetMac);
    if (!state.ws || state.ws.readyState !== WebSocket.OPEN) {
      logPacket("err", `Chưa kết nối server để gửi ${payload.cmd}`);
      return false;
    }
    const packet = { type: "command", ...payload };
    if (mac) packet.targetMac = mac;
    else if (Array.isArray(payload.targets)) packet.targets = payload.targets;
    else if (payload.cmd !== "ESTOP") {
      logPacket("err", `Chưa gán địa chỉ MAC cho lệnh ${payload.cmd}`);
      return false;
    }
    state.ws.send(JSON.stringify(packet));
    logPacket("tx", `CMD -> [${mac || "ALL"}] ${JSON.stringify(payload)}`);
    return true;
  }

  function triggerEstop() {
    stopAutoClimb();
    if (!state.ws || state.ws.readyState !== WebSocket.OPEN) {
      logPacket("err", "E-STOP cục bộ (WebSocket chưa mở)");
      return;
    }
    const targets = [state.macEsp1, state.macEsp2].map(normalizeMac).filter(Boolean);
    state.ws.send(JSON.stringify({ type: "command", cmd: "ESTOP", targets }));
    logPacket("err", "E-STOP KHẨN CẤP ĐÃ GỬI TOÀN HỆ THỐNG!");
  }

  function handleDeviceList(devices) {
    state.devices = devices;
    const onlineCount = devices.filter((d) => d.online).length;
    $("deviceCountTag").textContent = `${onlineCount} ESP online`;

    // Auto-assign MAC theo role neu o nhap dang trong
    for (const dev of devices) {
      if (!state.macEsp1 && dev.role && dev.role.toUpperCase().includes("FINGER")) {
        setAssignedMac(1, dev.mac);
      }
      if (!state.macEsp2 && dev.role && dev.role.toUpperCase().includes("SWING")) {
        setAssignedMac(2, dev.mac);
      }
    }

    renderDeviceList();
    updateSlotDots();
  }

  function handleTelemetry(msg) {
    const mac = normalizeMac(msg.mac);
    const data = msg.data || {};
    const existing = state.devices.find((d) => normalizeMac(d.mac) === mac);
    if (existing) {
      existing.online = true;
      existing.lastTelemetry = data;
      existing.rssi = data.rssi;
      existing.vbat = data.vbat;
    }

    if (mac === normalizeMac(state.macEsp1) || (msg.role && msg.role.toUpperCase().includes("FINGER"))) {
      if (typeof data.vbat === "number") {
        $("vbatVal").textContent = `${data.vbat.toFixed(2)} V`;
        const pill = $("vbatBadge");
        if (data.cutoff || data.vbat < 6.8) pill.classList.add("low");
        else pill.classList.remove("low");
      }
      updateChannelCards("fold", data.enc || [], data.pwm || [], data.inv || []);
    }

    if (mac === normalizeMac(state.macEsp2) || (msg.role && msg.role.toUpperCase().includes("SWING"))) {
      updateChannelCards("swing", data.enc || [], data.pwm || [], data.inv || []);
      if (typeof data.vib === "number") {
        $("vibSlider").value = String(data.vib);
        $("vibValText").textContent = `${data.vib}%`;
      }
      if (typeof data.valve === "number") {
        const tag = $("valveStateTag");
        tag.textContent = data.valve > 0 ? `ĐANG MỞ (${data.valve}%)` : "ĐANG ĐÓNG";
        tag.className = `tag ${data.valve > 0 ? "tag-ok" : "tag-ghost"}`;
      }
    }
    updateSlotDots();
  }

  function setAssignedMac(slot, macRaw) {
    const mac = normalizeMac(macRaw);
    if (slot === 1) {
      state.macEsp1 = mac;
      $("macEsp1Input").value = mac;
      localStorage.setItem(LS_MAC_1, mac);
    } else {
      state.macEsp2 = mac;
      $("macEsp2Input").value = mac;
      localStorage.setItem(LS_MAC_2, mac);
    }
    updateSlotDots();
  }

  function updateSlotDots() {
    const findOnline = (mac) =>
      state.devices.some((d) => normalizeMac(d.mac) === normalizeMac(mac) && d.online);

    const d1 = $("esp1StatusDot");
    const on1 = Boolean(state.macEsp1) && findOnline(state.macEsp1);
    d1.textContent = on1 ? "ONLINE" : "OFFLINE";
    d1.classList.toggle("online", on1);

    const d2 = $("esp2StatusDot");
    const on2 = Boolean(state.macEsp2) && findOnline(state.macEsp2);
    d2.textContent = on2 ? "ONLINE" : "OFFLINE";
    d2.classList.toggle("online", on2);
  }

  function renderDeviceList() {
    const box = $("deviceListBox");
    box.innerHTML = "";
    if (!state.devices.length) {
      box.innerHTML = `<div class="empty-msg">Chưa có ESP32 nào đăng ký. Bật nguồn robot hoặc mở Serial Monitor lấy MAC.</div>`;
      return;
    }

    for (const dev of state.devices) {
      const row = document.createElement("div");
      row.className = "device-item";

      const meta = document.createElement("div");
      meta.className = "device-meta";
      const badgeTxt = dev.online ? "ONLINE" : "OFFLINE";
      const extra = [
        dev.role || "ESP_NODE",
        dev.rssi != null ? `${dev.rssi} dBm` : null,
        dev.vbat != null ? `${Number(dev.vbat).toFixed(2)}V` : null,
      ]
        .filter(Boolean)
        .join(" · ");
      meta.innerHTML = `<strong class="mono">${dev.mac}</strong> <span class="hint">[${badgeTxt}] ${extra}</span>`;

      const btns = document.createElement("div");
      btns.className = "device-btns";

      const b1 = document.createElement("button");
      b1.type = "button";
      b1.className = "btn btn-xs btn-primary";
      b1.textContent = "Gán ESP1";
      b1.onclick = () => setAssignedMac(1, dev.mac);

      const b2 = document.createElement("button");
      b2.type = "button";
      b2.className = "btn btn-xs btn-ok";
      b2.textContent = "Gán ESP2";
      b2.onclick = () => setAssignedMac(2, dev.mac);

      btns.append(b1, b2);
      row.append(meta, btns);
      box.append(row);
    }
  }

  function bindHoldButton(btn, onPress, onRelease) {
    let active = false;
    const start = (e) => {
      e.preventDefault();
      if (active) return;
      active = true;
      onPress();
    };
    const end = (e) => {
      if (!active) return;
      e.preventDefault();
      active = false;
      onRelease();
    };
    btn.addEventListener("pointerdown", start);
    btn.addEventListener("pointerup", end);
    btn.addEventListener("pointerleave", end);
    btn.addEventListener("pointercancel", end);
  }

  function buildChannelCards(kind, items, targetSlot, posLabel, negLabel) {
    const container = $(kind === "fold" ? "foldChannelsBox" : "swingChannelsBox");
    container.innerHTML = "";
    for (const item of items) {
      const card = document.createElement("div");
      card.className = "ch-card";
      card.innerHTML = `
        <div class="ch-top">
          <span>${item.label}</span>
          <button type="button" class="btn btn-xs btn-ghost" data-inv="${kind}-${item.ch}">Đảo: +1</button>
        </div>
        <div class="ch-sub">${item.pins}</div>
        <div class="ch-stats">
          <span>Enc: <strong class="mono" id="${kind}-enc-${item.ch}">0</strong></span>
          <span>PWM: <strong class="mono" id="${kind}-pwm-${item.ch}">0%</strong></span>
        </div>
        <div class="ch-actions">
          <button type="button" class="btn btn-sm btn-ok hold-btn" id="${kind}-pos-${item.ch}">${posLabel}</button>
          <button type="button" class="btn btn-sm btn-primary hold-btn" id="${kind}-neg-${item.ch}">${negLabel}</button>
        </div>
      `;
      container.append(card);

      const getMac = () => (targetSlot === 1 ? state.macEsp1 : state.macEsp2);
      const getSpd = () => Number($("globalSpeedSlider").value) || 75;

      bindHoldButton(
        $(`${kind}-pos-${item.ch}`),
        () => sendCommand(getMac(), { cmd: "MOTOR_PWM", ch: item.ch, speed: getSpd() }),
        () => sendCommand(getMac(), { cmd: "MOTOR_PWM", ch: item.ch, speed: 0 })
      );
      bindHoldButton(
        $(`${kind}-neg-${item.ch}`),
        () => sendCommand(getMac(), { cmd: "MOTOR_PWM", ch: item.ch, speed: -getSpd() }),
        () => sendCommand(getMac(), { cmd: "MOTOR_PWM", ch: item.ch, speed: 0 })
      );

      card.querySelector(`[data-inv="${kind}-${item.ch}"]`).onclick = () => {
        sendCommand(getMac(), { cmd: "INVERT", ch: item.ch });
      };
    }
  }

  function updateChannelCards(kind, encArr, pwmArr, invArr) {
    for (let i = 0; i < 4; i++) {
      const eEl = $(`${kind}-enc-${i}`);
      const pEl = $(`${kind}-pwm-${i}`);
      const iEl = document.querySelector(`[data-inv="${kind}-${i}"]`);
      if (eEl && encArr[i] !== undefined) eEl.textContent = String(encArr[i]);
      if (pEl && pwmArr[i] !== undefined) pEl.textContent = `${pwmArr[i]}%`;
      if (iEl && invArr[i] !== undefined) iEl.textContent = `Đảo: ${invArr[i] > 0 ? "+1" : "-1"}`;
    }
  }

  function startAutoClimb() {
    if (state.gaitTimer) return;
    if (!state.macEsp1 || !state.macEsp2) {
      logPacket("err", "Cần gán đủ cả MAC ESP1 và ESP2 để chạy chu trình tự động.");
      return;
    }
    $("btnAutoClimb").disabled = true;
    $("btnStopClimb").disabled = false;
    state.gaitStep = 0;

    const runPhase = () => {
      const spd = Number($("globalSpeedSlider").value) || 75;
      const gripTicks = Number($("gripTicksInput").value) || 180;
      const phase = state.gaitStep % 4;
      if (phase === 0) {
        $("gaitPhaseLabel").textContent = "Pha 1/4: Bám cặp trước (FL+FR)";
        sendCommand(state.macEsp1, { cmd: "GRIP_PAIR", pair: "front", ticks: gripTicks, speed: spd });
        sendCommand(state.macEsp2, { cmd: "SWING_PAIR", pair: "rear", ticks: 70, speed: Math.min(80, spd) });
      } else if (phase === 1) {
        $("gaitPhaseLabel").textContent = "Pha 2/4: Bám cặp sau (RL+RR)";
        sendCommand(state.macEsp1, { cmd: "GRIP_PAIR", pair: "rear", ticks: gripTicks, speed: spd });
      } else if (phase === 2) {
        $("gaitPhaseLabel").textContent = "Pha 3/4: Nhả trước + Xoay tiến";
        sendCommand(state.macEsp1, { cmd: "GRIP_PAIR", pair: "front", ticks: 0, speed: spd });
        sendCommand(state.macEsp2, { cmd: "SWING_PAIR", pair: "front", ticks: 70, speed: Math.min(80, spd) });
      } else {
        $("gaitPhaseLabel").textContent = "Pha 4/4: Hút chân + Thu tâm";
        sendCommand(state.macEsp1, { cmd: "GRIP_ALL", ticks: gripTicks, speed: spd });
        sendCommand(state.macEsp2, { cmd: "CENTER_ALL", speed: Math.min(75, spd) });
      }
      state.gaitStep += 1;
    };

    runPhase();
    state.gaitTimer = setInterval(runPhase, 1400);
  }

  function stopAutoClimb() {
    if (state.gaitTimer) {
      clearInterval(state.gaitTimer);
      state.gaitTimer = null;
    }
    $("btnAutoClimb").disabled = false;
    $("btnStopClimb").disabled = true;
    $("gaitPhaseLabel").textContent = "Đang dừng";
  }

  function initTabs() {
    const buttons = document.querySelectorAll(".tab-btn");
    const panels = document.querySelectorAll(".tab-panel");
    for (const btn of buttons) {
      btn.addEventListener("click", () => {
        buttons.forEach((b) => b.classList.remove("active"));
        panels.forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        $(btn.dataset.tab).classList.add("active");
      });
    }
  }

  function init() {
    initTabs();
    $("wsUrlInput").value = detectDefaultWsUrl();
    $("macEsp1Input").value = state.macEsp1;
    $("macEsp2Input").value = state.macEsp2;

    buildChannelCards("fold", FOLD_CHANNELS, 1, "Gập (+)", "Duỗi (−)");
    buildChannelCards("swing", SWING_CHANNELS, 2, "Xoay +", "Xoay −");

    $("btnConnect").onclick = connectWs;
    $("btnDisconnect").onclick = () => disconnectWs(false);
    $("btnCheckHealth").onclick = checkHealth;
    $("btnEstop").onclick = triggerEstop;
    $("btnClearLog").onclick = () => ($("packetLog").innerHTML = "");

    $("btnSaveMacs").onclick = () => {
      setAssignedMac(1, $("macEsp1Input").value);
      setAssignedMac(2, $("macEsp2Input").value);
      logPacket("info", `Đã lưu MAC ESP1=${state.macEsp1 || "--"} | ESP2=${state.macEsp2 || "--"}`);
    };

    $("btnPingAll").onclick = () => {
      if (state.macEsp1) sendCommand(state.macEsp1, { cmd: "PING" });
      if (state.macEsp2) sendCommand(state.macEsp2, { cmd: "PING" });
    };

    $("btnZeroAll").onclick = () => {
      if (state.macEsp1) sendCommand(state.macEsp1, { cmd: "ZERO" });
      if (state.macEsp2) sendCommand(state.macEsp2, { cmd: "ZERO" });
    };

    $("globalSpeedSlider").oninput = (e) => {
      $("speedPctLabel").textContent = `${e.target.value}%`;
    };
    $("gripTicksInput").oninput = (e) => {
      $("gripTicksLabel").textContent = e.target.value;
    };

    $("btnAutoClimb").onclick = startAutoClimb;
    $("btnStopClimb").onclick = stopAutoClimb;

    $("btnGripAll").onclick = () => {
      sendCommand(state.macEsp1, {
        cmd: "GRIP_ALL",
        ticks: Number($("gripTicksInput").value) || 180,
        speed: Number($("globalSpeedSlider").value) || 75,
      });
    };
    $("btnReleaseAll").onclick = () => {
      sendCommand(state.macEsp1, {
        cmd: "RELEASE_ALL",
        ticks: 0,
        speed: Number($("globalSpeedSlider").value) || 75,
      });
    };
    $("btnGripFront").onclick = () => {
      sendCommand(state.macEsp1, {
        cmd: "GRIP_PAIR",
        pair: "front",
        ticks: Number($("gripTicksInput").value) || 180,
        speed: Number($("globalSpeedSlider").value) || 75,
      });
    };
    $("btnGripRear").onclick = () => {
      sendCommand(state.macEsp1, {
        cmd: "GRIP_PAIR",
        pair: "rear",
        ticks: Number($("gripTicksInput").value) || 180,
        speed: Number($("globalSpeedSlider").value) || 75,
      });
    };
    $("btnReleaseFront").onclick = () => {
      sendCommand(state.macEsp1, {
        cmd: "GRIP_PAIR",
        pair: "front",
        ticks: 0,
        speed: Number($("globalSpeedSlider").value) || 75,
      });
    };
    $("btnReleaseRear").onclick = () => {
      sendCommand(state.macEsp1, {
        cmd: "GRIP_PAIR",
        pair: "rear",
        ticks: 0,
        speed: Number($("globalSpeedSlider").value) || 75,
      });
    };
    $("btnCenterSwing").onclick = () => {
      sendCommand(state.macEsp2, {
        cmd: "CENTER_ALL",
        speed: Math.min(75, Number($("globalSpeedSlider").value) || 65),
      });
    };

    $("vibSlider").oninput = (e) => {
      const pct = Number(e.target.value);
      $("vibValText").textContent = `${pct}%`;
      sendCommand(state.macEsp2, { cmd: "VIB", pct });
    };
    document.querySelectorAll("[data-vib]").forEach((btn) => {
      btn.onclick = () => {
        const pct = Number(btn.dataset.vib);
        $("vibSlider").value = String(pct);
        $("vibValText").textContent = `${pct}%`;
        sendCommand(state.macEsp2, { cmd: "VIB", pct });
      };
    });

    $("btnValveOn").onclick = () => sendCommand(state.macEsp2, { cmd: "VALVE", on: true, pct: 100 });
    $("btnValveOff").onclick = () => sendCommand(state.macEsp2, { cmd: "VALVE", on: false, pct: 0 });

    window.addEventListener("keydown", (e) => {
      if (e.code === "Space" && document.activeElement.tagName !== "INPUT") {
        e.preventDefault();
        triggerEstop();
      }
    });

    // Tu dong ket noi neu dang chay chung origin FastAPI
    if (
      (window.location.protocol === "http:" || window.location.protocol === "https:") &&
      !window.location.hostname.endsWith("github.io")
    ) {
      connectWs();
      checkHealth();
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
