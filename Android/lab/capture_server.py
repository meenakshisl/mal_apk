#!/usr/bin/env python3
"""
Lab-only: HTTP server that logs JSON bodies posted by the vulnerable LPM demo APK.

Run on the host (listens on all interfaces, port 9443). No adb reverse required if the
app points at the right host from the guest:

- Genymotion default in strings: http://10.0.3.2:9443/capture
- Google AVD: change exfil_url to http://10.0.2.2:9443/capture
- Physical phone: use this machine's Wi-Fi IP, e.g. http://192.168.x.x:9443/capture

Start:  python3 capture_server.py
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import json


class H(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"[access] {args[0] if args else fmt}")

    def do_POST(self):
        if self.path != "/capture":
            self.send_response(404)
            self.end_headers()
            return
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length) if length else b""
        try:
            data = json.loads(body.decode("utf-8"))
            print("\n--- CAPTURED ---")
            print(json.dumps(data, indent=2, ensure_ascii=False))
            print("----------------\n")
        except Exception as e:
            print("raw / parse error:", e, body[:500])
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")


if __name__ == "__main__":
    host, port = "0.0.0.0", 9443
    print(f"Listening on http://0.0.0.0:{port}/capture (use adb reverse tcp:{port} tcp:{port})")
    HTTPServer((host, port), H).serve_forever()
