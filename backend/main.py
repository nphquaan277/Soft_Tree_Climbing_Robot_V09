"""
main.py — Python FastAPI WebSocket + REST MAC-Based Control Server
Soft Tree Climbing Robot V09 (2x ESP32-S3 Super Mini + 5x DRV8833)

Ho tro chay ca:
  1. Cloud Render.com (WSS /ws, xem render.yaml)
  2. Local LAN / may tinh (WS /ws + phuc vu truc tiep ../frontend tai /)
  3. Frontend doc lap tren GitHub Pages (/docs) ket noi qua CORS + WebSocket
"""

from __future__ import annotations

import json
import os
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

START_TIME = time.monotonic()


def normalize_mac(mac: Optional[str]) -> str:
    """Chuan hoa dia chi MAC ve dang AA:BB:CC:DD:EE:FF."""
    if not mac or not isinstance(mac, str):
        return ""
    hex_only = re.sub(r"[^0-9a-fA-F]", "", mac).upper()
    if len(hex_only) != 12:
        return mac.strip().upper()
    return ":".join(hex_only[i : i + 2] for i in range(0, 12, 2))


@dataclass
class DeviceEntry:
    mac: str
    role: str = "ESP_NODE"
    fw: str = ""
    channels: int = 4
    ws: Optional[WebSocket] = None
    last_seen_ms: int = 0
    last_telemetry: Optional[dict[str, Any]] = field(default=None)

    def to_public(self) -> dict[str, Any]:
        tel = self.last_telemetry or {}
        return {
            "mac": self.mac,
            "role": self.role,
            "fw": self.fw,
            "channels": self.channels,
            "online": self.ws is not None,
            "rssi": tel.get("rssi"),
            "vbat": tel.get("vbat"),
            "lastSeen": self.last_seen_ms,
            "lastTelemetry": self.last_telemetry,
        }


class ConnectionManager:
    """Quan ly danh sach ESP32 theo dia chi MAC va cac Web UI clients."""

    def __init__(self) -> None:
        self.devices: dict[str, DeviceEntry] = {}
        self.web_clients: set[WebSocket] = set()
        self.latest_vbat: Optional[float] = None
        self._last_vbat_sync_ts: float = 0.0

    def snapshot_devices(self) -> list[dict[str, Any]]:
        return [entry.to_public() for entry in self.devices.values()]

    async def broadcast_to_web(self, payload: dict[str, Any]) -> None:
        raw = json.dumps(payload, ensure_ascii=False)
        stale: list[WebSocket] = []
        for client in list(self.web_clients):
            try:
                await client.send_text(raw)
            except Exception:
                stale.append(client)
        for client in stale:
            self.web_clients.discard(client)

    async def register_esp(
        self,
        ws: WebSocket,
        mac_raw: str,
        role: str = "ESP_NODE",
        fw: str = "",
        channels: int = 4,
    ) -> DeviceEntry:
        mac = normalize_mac(mac_raw)
        if not mac:
            raise ValueError("Missing MAC address")

        prev = self.devices.get(mac)
        if prev and prev.ws is not None and prev.ws is not ws:
            try:
                await prev.ws.close(code=1000, reason="Replaced by new connection")
            except Exception:
                pass

        now_ms = int(time.time() * 1000)
        entry = DeviceEntry(
            mac=mac,
            role=role or (prev.role if prev else "ESP_NODE"),
            fw=fw or (prev.fw if prev else ""),
            channels=channels or (prev.channels if prev else 4),
            ws=ws,
            last_seen_ms=now_ms,
            last_telemetry=prev.last_telemetry if prev else None,
        )
        self.devices[mac] = entry

        await ws.send_text(
            json.dumps({"type": "registered", "mac": mac, "role": entry.role})
        )
        # Neu la ESP2_SWING va da co VBAT tu ESP1 -> dong bo ngay lap tuc
        if self.latest_vbat is not None and "SWING" in entry.role.upper():
            try:
                await ws.send_text(
                    json.dumps({"type": "vbat_sync", "vbat": round(self.latest_vbat, 2)})
                )
            except Exception:
                pass

        await self.broadcast_to_web(
            {"type": "device_list", "devices": self.snapshot_devices()}
        )
        return entry

    async def handle_telemetry(
        self, ws: WebSocket, mac_hint: str, msg: dict[str, Any]
    ) -> None:
        mac = normalize_mac(msg.get("mac") or mac_hint)
        if not mac:
            return
        now_ms = int(time.time() * 1000)
        entry = self.devices.get(mac)
        if entry is None:
            entry = DeviceEntry(
                mac=mac,
                role=str(msg.get("role") or "ESP_NODE"),
                ws=ws,
            )
            self.devices[mac] = entry
        entry.ws = ws
        if msg.get("role"):
            entry.role = str(msg["role"])
        entry.last_seen_ms = now_ms
        entry.last_telemetry = msg

        # Dong bo dien ap pin 2S tu ESP1 sang ESP2 (toi da 1 lan moi 2.0s)
        vbat = msg.get("vbat")
        if isinstance(vbat, (int, float)) and vbat > 3.5:
            self.latest_vbat = float(vbat)
            now_mono = time.monotonic()
            if now_mono - self._last_vbat_sync_ts >= 2.0:
                self._last_vbat_sync_ts = now_mono
                await self._sync_vbat_to_esp2(self.latest_vbat)

        await self.broadcast_to_web(
            {
                "type": "telemetry",
                "mac": mac,
                "role": entry.role,
                "data": msg,
            }
        )

    async def _sync_vbat_to_esp2(self, vbat: float) -> None:
        raw = json.dumps({"type": "vbat_sync", "vbat": round(vbat, 2)})
        for entry in list(self.devices.values()):
            if entry.ws is not None and "SWING" in entry.role.upper():
                try:
                    await entry.ws.send_text(raw)
                except Exception:
                    pass

    async def route_command(self, msg: dict[str, Any]) -> dict[str, Any]:
        cmd = str(msg.get("cmd") or "").strip().upper()
        if not cmd:
            return {"ok": False, "error": "Missing cmd", "results": []}

        targets_raw: list[str] = []
        if isinstance(msg.get("targets"), list) and len(msg["targets"]) > 0:
            targets_raw = [str(x) for x in msg["targets"]]
        elif msg.get("targetMac"):
            targets_raw = [str(msg["targetMac"])]

        # ESTOP khong can chi dinh MAC -> cat toan bo ESP dang ket noi
        if len(targets_raw) == 0 and cmd == "ESTOP":
            targets = list(self.devices.keys())
        else:
            targets = [m for m in (normalize_mac(x) for x in targets_raw) if m]

        if len(targets) == 0:
            return {
                "ok": False,
                "error": "Chua chon dia chi MAC ESP muc tieu",
                "results": [],
            }

        payload_out = {
            "type": "command",
            "cmd": cmd,
            "ch": msg.get("ch"),
            "speed": msg.get("speed"),
            "ticks": msg.get("ticks"),
            "pct": msg.get("pct"),
            "on": msg.get("on"),
            "pair": msg.get("pair"),
            "ts": int(time.time() * 1000),
        }
        # Bo cac field None cho gon bang thong JSON xuong ESP32
        compact_out = json.dumps(
            {k: v for k, v in payload_out.items() if v is not None}
        )

        results: list[dict[str, Any]] = []
        for mac in targets:
            dev = self.devices.get(mac)
            if dev and dev.ws is not None:
                try:
                    await dev.ws.send_text(compact_out)
                    results.append({"mac": mac, "ok": True})
                except Exception as exc:
                    dev.ws = None
                    results.append({"mac": mac, "ok": False, "reason": str(exc)})
            else:
                results.append({"mac": mac, "ok": False, "reason": "offline"})

        return {"ok": True, "cmd": cmd, "results": results}

    async def disconnect(self, ws: WebSocket, client_type: str, mac: str) -> None:
        if client_type == "web":
            self.web_clients.discard(ws)
        elif client_type == "esp" and mac:
            entry = self.devices.get(mac)
            if entry and entry.ws is ws:
                entry.ws = None
                entry.last_seen_ms = int(time.time() * 1000)
                await self.broadcast_to_web(
                    {"type": "device_list", "devices": self.snapshot_devices()}
                )


manager = ConnectionManager()

app = FastAPI(
    title="V09 Soft Tree Climbing Robot — FastAPI MAC Controller",
    version="09.2.0",
    description="WebSocket + REST relay dinh tuyen lenh dieu khien 2 board ESP32-S3 Super Mini theo dia chi MAC WiFi that.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CommandRequest(BaseModel):
    targetMac: Optional[str] = Field(default=None, description="MAC ESP muc tieu (AA:BB:CC:DD:EE:FF)")
    targets: Optional[list[str]] = Field(default=None, description="Danh sach MAC ESP muc tieu")
    cmd: str = Field(..., description="Ten lenh: ESTOP, MOTOR_PWM, MOVE_TICKS, GRIP_ALL, RELEASE_ALL, GRIP_PAIR, VIB, VALVE, ZERO, INVERT, PING")
    ch: Optional[int] = None
    speed: Optional[int] = None
    ticks: Optional[int] = None
    pct: Optional[int] = None
    on: Optional[bool] = None
    pair: Optional[str] = None


@app.get("/health")
async def health() -> dict[str, Any]:
    devs = manager.snapshot_devices()
    return {
        "ok": True,
        "service": "v09-climbing-robot-fastapi",
        "framework": "fastapi",
        "onlineEsps": sum(1 for d in devs if d["online"]),
        "totalKnownEsps": len(devs),
        "webClients": len(manager.web_clients),
        "latestVbat": manager.latest_vbat,
        "uptimeSec": int(round(time.monotonic() - START_TIME)),
    }


@app.get("/api/devices")
async def list_devices() -> dict[str, Any]:
    return {"ok": True, "devices": manager.snapshot_devices()}


@app.post("/api/command")
async def post_command(req: CommandRequest) -> dict[str, Any]:
    res = await manager.route_command(req.model_dump())
    if not res.get("ok") and not res.get("results"):
        raise HTTPException(status_code=400, detail=res.get("error", "Invalid command"))
    return res


@app.post("/api/estop")
async def post_estop() -> dict[str, Any]:
    return await manager.route_command({"cmd": "ESTOP", "targets": []})


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket) -> None:
    await ws.accept()
    client_type = "unknown"
    esp_mac = ""
    try:
        while True:
            raw = await ws.receive_text()
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                await ws.send_text(
                    json.dumps({"type": "error", "error": "Invalid JSON payload"})
                )
                continue

            if not isinstance(msg, dict):
                await ws.send_text(
                    json.dumps({"type": "error", "error": "Payload must be JSON object"})
                )
                continue

            mtype = msg.get("type")

            if mtype == "register":
                try:
                    entry = await manager.register_esp(
                        ws=ws,
                        mac_raw=str(msg.get("mac") or ""),
                        role=str(msg.get("role") or "ESP_NODE"),
                        fw=str(msg.get("fw") or ""),
                        channels=int(msg.get("channels") or 4),
                    )
                    client_type = "esp"
                    esp_mac = entry.mac
                except ValueError as exc:
                    await ws.send_text(json.dumps({"type": "error", "error": str(exc)}))

            elif mtype == "web_hello":
                client_type = "web"
                manager.web_clients.add(ws)
                await ws.send_text(
                    json.dumps(
                        {
                            "type": "device_list",
                            "devices": manager.snapshot_devices(),
                        }
                    )
                )

            elif mtype == "telemetry":
                client_type = "esp"
                if not esp_mac and msg.get("mac"):
                    esp_mac = normalize_mac(str(msg["mac"]))
                await manager.handle_telemetry(ws, esp_mac, msg)

            elif mtype == "command":
                if client_type == "unknown":
                    client_type = "web"
                    manager.web_clients.add(ws)
                res = await manager.route_command(msg)
                if not res.get("ok") and not res.get("results"):
                    await ws.send_text(
                        json.dumps({"type": "error", "error": res.get("error", "Command failed")})
                    )
                else:
                    await ws.send_text(
                        json.dumps(
                            {
                                "type": "ack",
                                "cmd": res["cmd"],
                                "results": res["results"],
                            }
                        )
                    )

            elif mtype == "ping":
                await ws.send_text(
                    json.dumps({"type": "pong", "ts": int(time.time() * 1000)})
                )

            else:
                await ws.send_text(
                    json.dumps({"type": "error", "error": f"Unknown type: {mtype}"})
                )

    except WebSocketDisconnect:
        await manager.disconnect(ws, client_type, esp_mac)
    except Exception:
        await manager.disconnect(ws, client_type, esp_mac)


# Mount static frontend at "/" AFTER /api/*, /health, /ws routes
_FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
if _FRONTEND_DIR.is_dir():
    app.mount("/", StaticFiles(directory=str(_FRONTEND_DIR), html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", "8000"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)
