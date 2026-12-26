"""Short-lived, consent-based browser diagnostics server."""
from datetime import datetime, timedelta, timezone
from secrets import token_urlsafe
from threading import Thread
from flask import Flask, jsonify, render_template, request, abort
from config import BROWSER_HOST, BROWSER_PORT, BROWSER_SESSION_MINUTES

app = Flask(__name__, template_folder="../templates")
app.config["JSON_SORT_KEYS"] = False
_sessions = {}
_results = {}

@app.get("/")
def home():
    token = request.args.get("session", "")
    if token not in _sessions or _sessions[token] < datetime.now(timezone.utc):
        abort(404)
    return render_template("diagnostics.html", session_token=token)

@app.post("/api/diagnostics")
def receive_diagnostics():
    payload = request.get_json(silent=True) or {}
    token = payload.get("session")
    if token not in _sessions or _sessions[token] < datetime.now(timezone.utc):
        abort(403)
    # Store only the fields explicitly collected by the consent page.
    allowed = {
        "userAgent", "language", "platform", "screen", "timezone",
        "batterySupported", "batteryLevel", "charging", "online"
    }
    _results[token] = {k: payload.get(k) for k in allowed if k in payload}
    _results[token]["received_at"] = datetime.now(timezone.utc).isoformat()
    return jsonify({"ok": True, "message": "Diagnostics received."})

@app.get("/api/result/<token>")
def get_result(token):
    if token not in _sessions:
        abort(404)
    return jsonify({"ready": token in _results, "result": _results.get(token)})

def run_browser_diagnostics():
    token = token_urlsafe(18)
    _sessions[token] = datetime.now(timezone.utc) + timedelta(minutes=BROWSER_SESSION_MINUTES)
    url = f"http://127.0.0.1:{BROWSER_PORT}/?session={token}"
    print("\nBrowser diagnostics server starting.")
    print(f"Open this link in a browser on THIS DEVICE:\n{url}")
    print("The page asks the visitor to consent before sending any diagnostics.")
    print("Press Ctrl+C here to stop the server.\n")

    def show_result():
        import time
        while _sessions.get(token, datetime.now(timezone.utc)) > datetime.now(timezone.utc):
            if token in _results:
                print("\n--- CONSENTED BROWSER DIAGNOSTICS ---")
                for key, value in _results[token].items():
                    print(f"{key}: {value}")
                _results.pop(token, None)
                _sessions.pop(token, None)
                print("\nSession completed.")
                return
            time.sleep(1)
        print("Session expired.")

    Thread(target=show_result, daemon=True).start()
    try:
        app.run(host=BROWSER_HOST, port=BROWSER_PORT, debug=False, use_reloader=False)
    except OSError as exc:
        print(f"Could not start server: {exc}")
        print("Check whether port 3333 is already in use.")
