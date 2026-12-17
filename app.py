import asyncio
import logging
import os
import platform
import re
import subprocess
import threading
import time

from bleak import BleakScanner
from bleak.exc import BleakError
from flask import Flask, jsonify, render_template

app = Flask(__name__, template_folder="web/templates", static_folder="web/static")

RADAR_MODE = os.environ.get("RADAR_MODE", "live").strip().lower()
if RADAR_MODE not in {"live", "demo"}:
    raise ValueError("RADAR_MODE must be either 'live' or 'demo'")

SCAN_INTERVAL_SECONDS = 5
BLUETOOTH_SCAN_SECONDS = 4
devices = {}
devices_lock = threading.Lock()
scanner_start_lock = threading.Lock()
scanners_started = False

DEMO_DEVICES = {
    "wifi_home": {
        "name": "Home Wi-Fi",
        "type": "wifi",
        "distance": 24,
        "angle": 35,
        "signal": 82,
    },
    "wifi_office": {
        "name": "Office Router",
        "type": "wifi",
        "distance": 58,
        "angle": 142,
        "signal": 64,
    },
    "wifi_guest": {
        "name": "Guest Network",
        "type": "wifi",
        "distance": 76,
        "angle": 255,
        "signal": 48,
    },
    "bt_speaker": {
        "name": "Bluetooth Speaker",
        "type": "bluetooth",
        "distance": 32,
        "angle": 88,
    },
    "bt_headphones": {
        "name": "Wireless Headphones",
        "type": "bluetooth",
        "distance": 45,
        "angle": 208,
    },
}


def _stable_angle(identifier):
    return sum((index + 1) * ord(char) for index, char in enumerate(identifier)) % 360


def parse_wifi_networks(output):
    """Parse English `netsh wlan show networks mode=bssid` output."""
    networks = {}
    current_ssid = None

    for line in output.splitlines():
        ssid_match = re.match(r"\s*SSID\s+\d+\s*:\s*(.*)$", line, re.IGNORECASE)
        if ssid_match:
            current_ssid = ssid_match.group(1).strip() or "Hidden network"
            continue

        signal_match = re.match(r"\s*Signal\s*:\s*(\d+)\s*%", line, re.IGNORECASE)
        if signal_match and current_ssid is not None:
            signal = min(100, max(0, int(signal_match.group(1))))
            existing = networks.get(current_ssid)
            if existing is None or signal > existing["signal"]:
                networks[current_ssid] = {
                    "name": current_ssid,
                    "type": "wifi",
                    "distance": round((100 - signal) * 0.8, 1),
                    "angle": _stable_angle("wifi:" + current_ssid),
                    "signal": signal,
                }

    return networks


def scan_wifi_once():
    result = subprocess.run(
        ["netsh", "wlan", "show", "networks", "mode=bssid"],
        capture_output=True,
        check=True,
        encoding="utf-8",
        errors="replace",
        timeout=10,
    )
    return parse_wifi_networks(result.stdout)


def _replace_device_type(device_type, found_devices):
    with devices_lock:
        stale_keys = [
            key for key, device in devices.items() if device["type"] == device_type
        ]
        for key in stale_keys:
            del devices[key]
        devices.update(found_devices)


def scan_wifi_loop():
    while True:
        try:
            found = scan_wifi_once()
        except (OSError, subprocess.SubprocessError) as error:
            app.logger.warning("Wi-Fi scan failed: %s", error)
        else:
            _replace_device_type("wifi", found)
        time.sleep(SCAN_INTERVAL_SECONDS)


async def scan_bluetooth_loop():
    while True:
        try:
            found = await BleakScanner.discover(timeout=BLUETOOTH_SCAN_SECONDS)
        except (BleakError, OSError) as error:
            app.logger.warning("Bluetooth scan failed: %s", error)
        else:
            discovered = {}
            for device in found:
                address = device.address
                rssi = device.rssi if device.rssi is not None else -80
                discovered["bluetooth:" + address] = {
                    "name": device.name or "Bluetooth device",
                    "type": "bluetooth",
                    "distance": round(min(abs(rssi) * 0.5, 100), 1),
                    "angle": _stable_angle("bluetooth:" + address),
                }
            _replace_device_type("bluetooth", discovered)
        await asyncio.sleep(SCAN_INTERVAL_SECONDS)


def _start_scanners_once():
    global scanners_started

    if RADAR_MODE == "demo":
        return

    with scanner_start_lock:
        if scanners_started:
            return
        scanners_started = True

    if platform.system() == "Windows":
        threading.Thread(target=scan_wifi_loop, name="wifi-scanner", daemon=True).start()
    else:
        app.logger.warning(
            "Live Wi-Fi scanning currently requires Windows and the netsh utility."
        )

    def run_bluetooth_scanner():
        asyncio.run(scan_bluetooth_loop())

    threading.Thread(
        target=run_bluetooth_scanner,
        name="bluetooth-scanner",
        daemon=True,
    ).start()


@app.before_request
def ensure_scanners_started():
    _start_scanners_once()


@app.route("/")
def index():
    return render_template("index.html", radar_mode=RADAR_MODE)


@app.route("/get_devices")
def get_devices():
    if RADAR_MODE == "demo":
        return jsonify(list(DEMO_DEVICES.values()))

    with devices_lock:
        snapshot = [device.copy() for device in devices.values()]
    snapshot.sort(key=lambda device: (device["type"], device["name"].casefold()))
    return jsonify(snapshot)


@app.route("/healthz")
def health_check():
    return jsonify(status="ok", mode=RADAR_MODE)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    app.run(
        host="127.0.0.1",
        port=int(os.environ.get("PORT", "5000")),
        debug=False,
        use_reloader=False,
    )
