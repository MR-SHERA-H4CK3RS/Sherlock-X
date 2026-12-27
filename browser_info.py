
"""
SHERLOCK-X Browser Diagnostics
Consent-based browser information collection.
Supports local Flask and ngrok HTTPS tunnels.
"""

import ipaddress
import time

from datetime import datetime, timedelta, timezone
from secrets import token_urlsafe
from threading import Thread

from flask import (
    Flask,
    jsonify,
    render_template,
    request,
    abort
)

from werkzeug.middleware.proxy_fix import ProxyFix

from config import (
    BROWSER_HOST,
    BROWSER_PORT,
    BROWSER_SESSION_MINUTES
)


# Flask application
app = Flask(
    __name__,
    template_folder="../templates"
)

app.config["JSON_SORT_KEYS"] = False

# Trust one forwarding proxy (ngrok) for the visitor IP.
# Keep the Flask server bound to localhost.
app.wsgi_app = ProxyFix(
    app.wsgi_app,
    x_for=1,
    x_proto=1
)

# Temporary session storage
_sessions = {}
_results = {}


def get_public_ip():
    """
    Get the visitor's public IP address.

    Behind ngrok, ProxyFix uses the forwarded client IP.
    Private and invalid addresses are rejected.
    """

    address = request.remote_addr or ""

    try:
        ip = ipaddress.ip_address(address.strip())

        if ip.is_global:
            return str(ip)

    except ValueError:
        pass

    return "Unavailable"


def cleanup_sessions():
    """Remove expired sessions and stored results."""

    now = datetime.now(timezone.utc)

    expired = [
        token
        for token, expiry in _sessions.items()
        if expiry < now
    ]

    for token in expired:
        _sessions.pop(token, None)
        _results.pop(token, None)


@app.get("/")
def home():
    """Display the consent-based diagnostics page."""

    cleanup_sessions()

    token = request.args.get("session", "")

    if (
        token not in _sessions
        or _sessions[token] < datetime.now(timezone.utc)
    ):
        abort(404)

    return render_template(
        "diagnostics.html",
        session_token=token
    )


@app.post("/api/diagnostics")
def receive_diagnostics():
    """
    Receive browser diagnostics after visitor consent.
    Public IP is captured only when this endpoint is submitted.
    """

    cleanup_sessions()

    payload = request.get_json(silent=True) or {}

    token = payload.get("session")

    if (
        not isinstance(token, str)
        or token not in _sessions
        or _sessions[token] < datetime.now(timezone.utc)
    ):
        abort(403)

    if token in _results:
        return jsonify({
            "ok": False,
            "message": "This diagnostic session has already been used."
        }), 409

    # Accept both the older camelCase fields and
    # the newer snake_case fields from diagnostics.html.

    field_mapping = {
        "user_agent": ("user_agent", "userAgent"),
        "language": ("language",),
        "platform": ("platform",),
        "screen": ("screen",),
        "timezone": ("timezone",),
        "online": ("online",),
        "battery_level": ("battery_level", "batteryLevel"),
        "battery_charging": ("battery_charging", "charging"),
        "battery_supported": ("battery_supported", "batterySupported")
    }

    diagnostics = {}

    for output_name, input_names in field_mapping.items():
        for input_name in input_names:
            if input_name in payload:
                diagnostics[output_name] = payload[input_name]
                break

    # Public IP is obtained server-side, not from browser input.
    diagnostics["public_ip"] = get_public_ip()

    diagnostics["received_at"] = (
        datetime.now(timezone.utc).isoformat()
    )

    # Save the result for this session.
    _results[token] = diagnostics

    return jsonify({
        "ok": True,
        "message": "Diagnostics received successfully."
    })


@app.get("/api/result/<token>")
def get_result(token):
    """Retrieve the result for the active session."""

    cleanup_sessions()

    if token not in _sessions:
        abort(404)

    return jsonify({
        "ready": token in _results,
        "result": _results.get(token)
    })


def run_browser_diagnostics():
    """Start the temporary browser diagnostics server."""

    cleanup_sessions()

    token = token_urlsafe(18)

    _sessions[token] = (
        datetime.now(timezone.utc)
        + timedelta(minutes=BROWSER_SESSION_MINUTES)
    )

    url = (
        f"http://127.0.0.1:{BROWSER_PORT}"
        f"/?session={token}"
    )

    print("\n" + "=" * 48)
    print("       SHERLOCK-X BROWSER DIAGNOSTICS")
    print("=" * 48)

    print("\nBrowser diagnostics server starting.")
    print("\nOpen this link on THIS DEVICE:")
    print(url)

    print("\nFor public access through ngrok:")
    print(f"ngrok http {BROWSER_PORT}")

    print("\nThe visitor must explicitly consent.")
    print("Public IP is collected only after consent.")
    print("\nPress Ctrl+C to stop the server.")
    print("=" * 48 + "\n")

    def show_result():
        """Wait for the visitor's consented submission."""

        while (
            _sessions.get(token, datetime.now(timezone.utc))
            > datetime.now(timezone.utc)
        ):

            if token in _results:

                print("\n")
                print("=" * 48)
                print("   CONSENTED BROWSER DIAGNOSTICS")
                print("=" * 48)

                for key, value in _results[token].items():
                    print(f"{key}: {value}")

                print("=" * 48)
                print("Diagnostic session completed.")
                print("=" * 48 + "\n")

                _results.pop(token, None)
                _sessions.pop(token, None)

                return

            time.sleep(1)

        print("\n[!] Diagnostic session expired.")

        _sessions.pop(token, None)
        _results.pop(token, None)

    Thread(
        target=show_result,
        daemon=True
    ).start()

    try:
        app.run(
            host=BROWSER_HOST,
            port=BROWSER_PORT,
            debug=False,
            use_reloader=False
        )

    except OSError as exc:
        print(f"\n[ERROR] Could not start server: {exc}")
        print(f"[INFO] Check whether port {BROWSER_PORT} is already in use.")
