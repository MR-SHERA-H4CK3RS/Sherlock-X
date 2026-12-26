# SHERLOCK-X

A Python-based, consent-oriented OSINT and browser diagnostics toolkit for Termux.

## Modules

1. **IP intelligence** — parses IPv4/IPv6 addresses, identifies private/non-global addresses, and optionally queries approximate public-IP geolocation. Private IP addresses do not reveal physical locations.
2. **Phone metadata** — uses the `phonenumbers` library for numbering-plan validity, region, carrier metadata, number type and time zones. It does not identify subscribers or locate phones.
3. **Browser diagnostics** — runs a short-lived Flask page on port `3333`. The visitor must explicitly consent before browser diagnostics are sent. Battery details appear only when supported by the browser.

## Requirements

- Android with Termux
- Python 3
- Internet access for installation and optional public-IP lookup

## Install in Termux

```bash
git clone https://github.com/YOUR-USERNAME/SHERLOCK-X.git
cd SHERLOCK-X
bash install.sh
```

Or install dependencies manually:

```bash
pkg install python
python -m pip install -r requirements.txt
python main.py
```

## Browser diagnostics

Choose option 3. Open the displayed `http://127.0.0.1:3333/...` link in a browser on the same phone. The browser page clearly describes the fields and requires a consent click.

The server binds to `127.0.0.1` by default, so it is not exposed to other devices or the public internet. The session expires after 15 minutes. Stop the server with Ctrl+C.

## Limitations and privacy

- Private IP addresses (for example `192.168.x.x`, `10.x.x.x`, and `172.16.x.x`–`172.31.x.x`) are local network addresses, not GPS coordinates.
- Public-IP geolocation is approximate and can point to an ISP gateway or VPN exit.
- Phone metadata comes from public numbering-plan data and may be incomplete or outdated.
- Browser APIs vary by browser and operating system. Battery API may be unavailable.
- This project does not collect GPS, contacts, camera, microphone, files, browsing history or subscriber records.
- Use only on systems, numbers and devices you are authorized to inspect.

## Project structure

```text
SHERLOCK-X/
├── main.py
├── config.py
├── requirements.txt
├── install.sh
├── README.md
├── modules/
│   ├── __init__.py
│   ├── ip_lookup.py
│   ├── phone_lookup.py
│   └── browser_info.py
└── templates/
    └── diagnostics.html
```

## License

MIT — see `LICENSE`.
