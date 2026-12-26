"""IP address inspection. Private IPs are never treated as physical locations."""
import ipaddress
import json
import urllib.request
import urllib.error

def public_ip_details(ip):
    # ipapi.co provides approximate public-IP geolocation; it is not GPS.
    url = f"https://ipapi.co/{ip}/json/"
    request = urllib.request.Request(url, headers={"User-Agent": "SHERLOCK-X/1.0"})
    with urllib.request.urlopen(request, timeout=8) as response:
        data = json.loads(response.read().decode("utf-8"))
    if data.get("error"):
        raise ValueError(data.get("reason", "Geolocation provider rejected the query"))
    return data

def run_ip_lookup():
    raw = input("Enter an IPv4 or IPv6 address: ").strip()
    try:
        address = ipaddress.ip_address(raw)
    except ValueError:
        print("Invalid IP address.")
        return

    print(f"\nIP: {address}")
    print(f"Version: IPv{address.version}")
    print(f"Private: {'Yes' if address.is_private else 'No'}")
    print(f"Loopback: {'Yes' if address.is_loopback else 'No'}")
    print(f"Multicast: {'Yes' if address.is_multicast else 'No'}")
    print(f"Reserved: {'Yes' if address.is_reserved else 'No'}")

    if address.is_private or address.is_loopback or address.is_link_local:
        print("\nThis is not a public-routable address.")
        print("A private IP does not reveal a person's physical or Google Maps location.")
        return
    if not address.is_global:
        print("\nThis address is not globally routable; no geolocation lookup was attempted.")
        return

    consent = input("\nLook up approximate public-IP network location online? [y/N]: ").strip().lower()
    if consent != "y":
        return
    try:
        data = public_ip_details(str(address))
        for label, key in [
            ("IP", "ip"), ("City", "city"), ("Region", "region"),
            ("Country", "country_name"), ("Postal code", "postal"),
            ("Latitude", "latitude"), ("Longitude", "longitude"),
            ("Organisation / ISP", "org"), ("Timezone", "timezone")
        ]:
            if data.get(key) not in (None, ""):
                print(f"{label}: {data[key]}")
        lat, lon = data.get("latitude"), data.get("longitude")
        if lat is not None and lon is not None:
            print(f"Approximate map: https://www.google.com/maps?q={lat},{lon}")
        print("\nNote: IP geolocation is approximate and may identify an ISP gateway.")
    except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
        print(f"Lookup failed: {exc}")
