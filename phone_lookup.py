"""Phone number metadata using the public phonenumbers numbering-plan library."""
import phonenumbers
from phonenumbers import carrier, geocoder, timezone
from phonenumbers.phonenumberutil import number_type

TYPE_NAMES = {
    0: "Fixed line", 1: "Mobile", 2: "Fixed line or mobile",
    3: "Toll-free", 4: "Premium rate", 5: "Shared cost",
    6: "VoIP", 7: "Personal number", 8: "Pager",
    9: "UAN", 10: "Voicemail", -1: "Unknown"
}

def run_phone_lookup():
    raw = input("Phone number (include country code, e.g. +14155552671): ").strip()
    if not raw:
        print("No number entered.")
        return
    try:
        number = phonenumbers.parse(raw, None)
    except phonenumbers.NumberParseException as exc:
        print(f"Could not parse number: {exc}")
        return

    print("\n--- PHONE METADATA ---")
    print(f"International: {phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.INTERNATIONAL)}")
    print(f"E.164: {phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.E164)}")
    print(f"Possible: {'Yes' if phonenumbers.is_possible_number(number) else 'No'}")
    print(f"Valid according to numbering plan: {'Yes' if phonenumbers.is_valid_number(number) else 'No'}")
    print(f"Country/region: {geocoder.region_code_for_number(number) or 'Unknown'}")
    print(f"Geographic description: {geocoder.description_for_number(number, 'en') or 'Not available'}")
    print(f"Carrier metadata: {carrier.name_for_number(number, 'en') or 'Not available'}")
    print(f"Number type: {TYPE_NAMES.get(number_type(number), 'Unknown')}")
    zones = timezone.time_zones_for_number(number)
    print(f"Time zones: {', '.join(zones) if zones else 'Not available'}")
    print("\nThis is numbering-plan metadata, not subscriber identity, live location, or proof of current carrier.")
