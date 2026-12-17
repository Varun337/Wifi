import pywifi
import time
import math

devices = {}

def calculate_distance(rssi):

    txPower = -50

    if rssi == 0:
        return 0

    ratio = rssi / txPower

    if ratio < 1:
        return round(math.pow(ratio, 10), 2)

    else:
        return round(0.89976 * math.pow(ratio, 7.7095) + 0.111, 2)


def scan():

    global devices

    wifi = pywifi.PyWiFi()

    iface = wifi.interfaces()[0]

    while True:

        iface.scan()

        time.sleep(3)

        results = iface.scan_results()

        devices.clear()

        angle = 0

        for net in results:

            name = net.ssid or "Unknown"

            rssi = net.signal

            distance = calculate_distance(rssi) * 100

            devices[name] = {

                "name": name,
                "distance": distance,
                "angle": angle,
                "type": "wifi"

            }

            angle += 30


def get_devices():

    return list(devices.values())
