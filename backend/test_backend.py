"""
test_backend.py — Automated pytest suite for V09 FastAPI MAC Controller.
Tests REST endpoints, WebSocket MAC registration, targeted command routing,
offline MAC handling, telemetry + VBAT sync, and emergency E-STOP broadcast.
"""

from fastapi.testclient import TestClient
from main import app, manager, normalize_mac


def _reset_manager() -> None:
    manager.devices.clear()
    manager.web_clients.clear()
    manager.latest_vbat = None
    manager._last_vbat_sync_ts = 0.0


def test_normalize_mac():
    assert normalize_mac("aa-bb-cc-dd-ee-01") == "AA:BB:CC:DD:EE:01"
    assert normalize_mac("aabb.ccdd.ee02") == "AA:BB:CC:DD:EE:02"
    assert normalize_mac("  aa:bb:cc:dd:ee:ff ") == "AA:BB:CC:DD:EE:FF"


def test_health_and_empty_devices():
    _reset_manager()
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["ok"] is True
    assert body["framework"] == "fastapi"
    assert body["onlineEsps"] == 0

    d = client.get("/api/devices")
    assert d.status_code == 200
    assert d.json() == {"ok": True, "devices": []}


def test_mac_routing_telemetry_vbat_sync_and_rest_estop():
    _reset_manager()
    client = TestClient(app)

    with (
        client.websocket_connect("/ws") as ws_web,
        client.websocket_connect("/ws") as ws_esp1,
        client.websocket_connect("/ws") as ws_esp2,
    ):
        # 1. Web client says hello -> empty list
        ws_web.send_json({"type": "web_hello"})
        init_list = ws_web.receive_json()
        assert init_list["type"] == "device_list"
        assert init_list["devices"] == []

        # 2. ESP1 & ESP2 register by real MAC
        ws_esp1.send_json({
            "type": "register",
            "mac": "24:58:7c:aa:11:01",
            "role": "ESP1_FINGERS",
            "fw": "V09.2.0-FASTAPI-MAC",
            "channels": 4,
        })
        reg1 = ws_esp1.receive_json()
        assert reg1 == {"type": "registered", "mac": "24:58:7C:AA:11:01", "role": "ESP1_FINGERS"}
        dl1 = ws_web.receive_json()
        assert len(dl1["devices"]) == 1

        ws_esp2.send_json({
            "type": "register",
            "mac": "24:58:7c:aa:11:02",
            "role": "ESP2_SWING",
            "fw": "V09.2.0-FASTAPI-MAC",
            "channels": 6,
        })
        reg2 = ws_esp2.receive_json()
        assert reg2 == {"type": "registered", "mac": "24:58:7C:AA:11:02", "role": "ESP2_SWING"}
        dl2 = ws_web.receive_json()
        assert len(dl2["devices"]) == 2

        # 3. Web sends MOTOR_PWM targeting ONLY ESP1 MAC
        ws_web.send_json({
            "type": "command",
            "targetMac": "24:58:7C:AA:11:01",
            "cmd": "MOTOR_PWM",
            "ch": 0,
            "speed": 75,
        })
        ack = ws_web.receive_json()
        assert ack["type"] == "ack"
        assert ack["cmd"] == "MOTOR_PWM"
        assert ack["results"] == [{"mac": "24:58:7C:AA:11:01", "ok": True}]

        esp1_cmd = ws_esp1.receive_json()
        assert esp1_cmd["type"] == "command"
        assert esp1_cmd["cmd"] == "MOTOR_PWM"
        assert esp1_cmd["ch"] == 0
        assert esp1_cmd["speed"] == 75

        # 4. Web sends command to offline MAC -> ack ok=False
        ws_web.send_json({
            "type": "command",
            "targetMac": "FF:EE:DD:CC:BB:00",
            "cmd": "PING",
        })
        ack_off = ws_web.receive_json()
        assert ack_off["results"] == [{"mac": "FF:EE:DD:CC:BB:00", "ok": False, "reason": "offline"}]

        # 5. ESP1 telemetry updates Web UI AND triggers vbat_sync to ESP2
        ws_esp1.send_json({
            "type": "telemetry",
            "mac": "24:58:7C:AA:11:01",
            "role": "ESP1_FINGERS",
            "vbat": 7.85,
            "rssi": -54,
            "enc": [12, 0, 0, 0],
            "pwm": [75, 0, 0, 0],
        })
        tel_web = ws_web.receive_json()
        assert tel_web["type"] == "telemetry"
        assert tel_web["mac"] == "24:58:7C:AA:11:01"
        assert tel_web["data"]["vbat"] == 7.85

        vbat_sync = ws_esp2.receive_json()
        assert vbat_sync == {"type": "vbat_sync", "vbat": 7.85}

        # 6. REST /api/command & /api/estop broadcast
        r_cmd = client.post("/api/command", json={
            "targetMac": "24:58:7C:AA:11:02",
            "cmd": "VIB",
            "pct": 60,
        })
        assert r_cmd.status_code == 200
        assert r_cmd.json()["results"] == [{"mac": "24:58:7C:AA:11:02", "ok": True}]
        assert ws_esp2.receive_json()["cmd"] == "VIB"

        r_estop = client.post("/api/estop")
        assert r_estop.status_code == 200
        assert len(r_estop.json()["results"]) == 2
        assert ws_esp1.receive_json()["cmd"] == "ESTOP"
        assert ws_esp2.receive_json()["cmd"] == "ESTOP"
