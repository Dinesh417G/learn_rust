"""The JSON page (json.html) run in a real browser: starts the release ws_json server, waits for the page (opened by
hand or by the teacher's browser tool at http://localhost:3001/) to post back its counter text and its canvas, saves
them as browser_json.out and browser_json.png, and stops the server.

The page itself is the course's json.html, unchanged. After its 200,000 points the browser is asked (from the
browser's console) to POST `counter text` + the canvas as a PNG data URL to http://127.0.0.1:3098/.

Usage: python notes/book/rs5/code/browser_catch.py
"""
import base64
import http.server
import pathlib
import subprocess
import threading

HERE = pathlib.Path(__file__).resolve().parent
EXE = HERE / "ws" / "target" / "release" / "ws_json.exe"
got = threading.Event()


class Catch(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"])).decode()
        text, _, data_url = body.partition("\n")
        (HERE / "browser_json.png").write_bytes(base64.b64decode(data_url.split(",", 1)[1]))
        (HERE / "browser_json.out").write_text(
            "$ cargo run --release -p ws_json   (then http://localhost:3001/ opened in Chrome)\n"
            f"  (the page's counter line:) {text}\n", encoding="utf-8")
        self.send_response(204)
        self.end_headers()
        got.set()

    def log_message(self, *a):
        pass


server = subprocess.Popen([str(EXE)], cwd=HERE / "ws")
catcher = http.server.HTTPServer(("127.0.0.1", 3098), Catch)
threading.Thread(target=catcher.serve_forever, daemon=True).start()
print("ready", flush=True)
got.wait(600)
catcher.shutdown()
server.kill()
print("saved" if got.is_set() else "timed out")
