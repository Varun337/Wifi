import asyncio
import math
from bleak import BleakScanner

devices = {}

# distance formula
def calculate_distance(rssi):

    txPower = -59

    if rssi == 0:
        return 0

    ratio = rssi / txPower

    if ratio < 1:
        return round(math.pow(ratio, 10), 2)

    else:
        return round(0.89976 * math.pow(ratio, 7.7095) + 0.111, 2)


async def scan():

    global devices

    while True:

        found = await BleakScanner.discover()

        devices.clear()

        angle = 0

        for d in found:

            name = d.name or "Unknown"

            rssi = d.rssi or -80

            distance = calculate_distance(rssi) * 100

            devices[d.address] = {

                "name": name,
                "distance": distance,
                "angle": angle,
                "type": "bluetooth"

            }

            angle += 30

        await asyncio.sleep(3)


def get_devices():

    return list(devices.values())


def start():

    loop = asyncio.new_event_loop()

    asyncio.set_event_loop(loop)

    loop.run_until_complete(scan())
