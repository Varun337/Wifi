import random
import json
import os
from datetime import datetime
from risk import calculate_risk
from distance import estimate_distance

LOG_FILE = os.path.join(os.path.dirname(__file__), "..", "logs", "log.json")


def scan_wifi():

    networks = [

        {"ssid": "HomeWiFi", "bssid": "AA:BB:CC:01", "level": -40},

        {"ssid": "CafeWiFi", "bssid": "AA:BB:CC:02", "level": -65},

        {"ssid": "OpenWiFi", "bssid": "AA:BB:CC:03", "level": -80},

    ]

    for net in networks:

        net["level"] += random.randint(-5, 5)

        net["time"] = datetime.now().strftime("%H:%M:%S")

        net["risk"] = calculate_risk(net)

        net["distance"] = estimate_distance(net["level"])

    return networks


def save_log(networks):

    with open(LOG_FILE, "a") as f:

        for net in networks:

            f.write(json.dumps(net) + "\n")


if __name__ == "__main__":

    nets = scan_wifi()

    save_log(nets)

    print(nets)
