import asyncio
from bleak import BleakScanner
import json
import os
from datetime import datetime

LOG_FILE = os.path.join(os.path.dirname(__file__), "..", "logs", "bt_log.json")


async def scan_bt():

    devices = await BleakScanner.discover()

    results = []

    for d in devices:

        device = {

            "name": d.name,

            "mac": d.address,

            "time": datetime.now().strftime("%H:%M:%S")

        }

        results.append(device)

    save_log(results)

    print(results)


def save_log(devices):

    with open(LOG_FILE, "a") as f:

        for d in devices:

            f.write(json.dumps(d) + "\n")


asyncio.run(scan_bt())
