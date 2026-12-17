# SOPHIA Wi-Fi & Bluetooth Radar

A small Flask app that plots nearby Wi-Fi networks and Bluetooth devices on a radar-style dashboard. It has two modes:

- **Online demo:** displays clearly marked sample devices. A hosted web server cannot scan the Wi-Fi or Bluetooth hardware of someone visiting the site.
- **Local scan:** scans the computer running the app. Wi-Fi scanning currently uses Windows `netsh`; Bluetooth scanning uses Bleak and requires a working Bluetooth adapter.

The radar is an educational visualization, not a precise measuring tool. Range values are rough signal-based estimates.

## Features

- Separate colors and counts for Wi-Fi and Bluetooth
- Radar plot and device list that refresh automatically
- Demo mode that works without wireless hardware
- Local scanning mode for a Windows computer
- Responsive layout for desktop and mobile
- No third-party analytics or external device-data service

## Run locally

Use Python 3.10 or later. In PowerShell, from the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Run the online-style sample locally:

```powershell
$env:RADAR_MODE = "demo"
python app.py
```

Or scan the computer running the app:

```powershell
$env:RADAR_MODE = "live"
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). Live scanning is the default when `RADAR_MODE` is not set. On Windows, make sure Wi-Fi and Bluetooth are enabled. Wi-Fi results come from Windows' visible-network scan; Bluetooth results depend on the adapter, operating system, and device discoverability. The app does not connect to detected devices.

To run the tests:

```powershell
python -m unittest discover -s tests -v
```

## Deploy an online demo

The included `render.yaml` configures a Render web service in **demo mode**, so the hosted page can be tried without access to the hosting machine's radios.

1. Push this project to a GitHub repository.
2. In Render, create a new **Blueprint** and select that repository.
3. Confirm the settings from `render.yaml` and deploy.

The deployment uses generated sample data only. Do not change the hosted service to live mode expecting it to scan visitors' devices; it would only scan the server host, which usually has no Wi-Fi or Bluetooth radio access.

## How it works

```text
Browser dashboard
       |
       | polls /get_devices
       v
Flask app
   |             |
   | demo mode   | live mode
   v             v
sample data   Windows Wi-Fi scan + Bleak Bluetooth scan
```

`/healthz` provides a small health-check response. The browser uses the same `/get_devices` endpoint in both modes.

## Limitations

- Live Wi-Fi scanning currently supports Windows only.
- An online deployment cannot read the visitor's device radios. The public deployment therefore uses sample data.
- Device discovery varies by adapter, operating-system permissions, signal strength, and whether a device/network is discoverable or broadcasting.
- Multiple access points using the same Wi-Fi network name are represented by one radar entry.
- Range and radar positions are illustrative estimates; walls, interference, antenna design, and hardware affect real signal strength.

## Contributing

Bug reports and small improvements are welcome. Please include your operating system, Python version, run mode (`demo` or `live`), and any relevant error message. Avoid including private network names or Bluetooth addresses in public reports.
