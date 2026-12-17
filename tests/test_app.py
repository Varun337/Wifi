import os
import unittest

os.environ["RADAR_MODE"] = "demo"

from app import app, parse_wifi_networks


class RadarAppTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_demo_feed_includes_both_wireless_types(self):
        response = self.client.get("/get_devices")

        self.assertEqual(response.status_code, 200)
        devices = response.get_json()
        self.assertEqual(
            {device["type"] for device in devices},
            {"wifi", "bluetooth"},
        )

    def test_health_endpoint_reports_demo_mode(self):
        response = self.client.get("/healthz")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "ok", "mode": "demo"})

    def test_wifi_parser_keeps_strongest_bssid_per_network(self):
        output = """\
SSID 1 : CafeNet
    BSSID 1 : 00:11:22:33:44:55
         Signal             : 61%
    BSSID 2 : 00:11:22:33:44:66
         Signal             : 77%
SSID 2 : StudioNet
    BSSID 1 : 00:11:22:33:44:77
         Signal             : 42%
"""
        networks = parse_wifi_networks(output)

        self.assertEqual(set(networks), {"CafeNet", "StudioNet"})
        self.assertEqual(networks["CafeNet"]["signal"], 77)
        self.assertEqual(networks["CafeNet"]["distance"], 18.4)


if __name__ == "__main__":
    unittest.main()
