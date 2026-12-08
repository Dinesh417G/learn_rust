"""Build and run the Book 9 workspace (ws/, Foundations Module 3 lessons 3.13-3.16) offline and save the
REAL output as <name>.out next to this file.

Usage: python notes/book/f3c/code/ws_run.py [tracing|database|web|thumbs ...]   (no argument: all)
Colour codes in log lines are removed for print. Timed lines get a [n.n s] column from this runner's clock.
The database steps start from nothing every time: the database file and the migrations folder are deleted, then the
real sqlx command line (sqlx-cli) creates them again. Servers are started, asked over HTTP by this runner (like a
browser would), and stopped.
"""
import os
import pathlib
import re
import shutil
import subprocess
import sys
import threading
import time

HERE = pathlib.Path(__file__).resolve().parent
WS = HERE / "ws"
DEBUG = WS / "target" / "debug"
ANSI = re.compile(r"\x1b\[[0-9;]*m")
TS = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+Z")


def save(name, lines):
    (HERE / f"{name}.out").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"{name:22} {len(lines)} lines")


def clean(text):
    return ANSI.sub("", text)


def cargo(*args):
    return subprocess.run(["cargo", *args, "--offline", "--color", "never"], cwd=WS, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def run(exe, cwd=WS, env=None, timeout=60):
    e = dict(os.environ)
    e.pop("RUST_LOG", None)
    e.update(env or {})
    r = subprocess.run([str(DEBUG / f"{exe}.exe")], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=timeout, env=e)
    return clean(r.stdout + r.stderr).rstrip().splitlines()


def once(name, exe, label, cwd=WS, env=None):
    save(name, [f"$ {label}"] + run(exe, cwd, env))


def shell(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", shell=True)
    return clean(r.stdout + r.stderr).rstrip().splitlines()


def compile_stop(name, args, label, first_only=True, max_lines=None):
    r = cargo(*args)
    out, taking = [], False
    for l in r.stderr.splitlines():
        l = l.rstrip()
        if re.match(r"^(error|warning)(\[\w+\])?: ", l) and not re.match(
                r"^(error: aborting|error: could not|warning: `|warning: \d+ warning)", l):
            if out:
                if first_only:
                    break
                out.append("")
            taking = True
        if taking:
            if l == "" or l.lstrip().startswith("help:"):
                taking = False
                continue
            if "-->" in l:
                l = re.sub(r"--> .*[\\/]", "--> ", l)
            out.append(l)
    if max_lines and len(out) > max_lines:
        out = out[:max_lines] + ["   ... (rest of the message cut)"]
    save(name, [f"$ {label}"] + out)


# ------------------------------------------------------------------------------------------------ 3.13 tracing
def tracing_part():
    print(cargo("build", "-q", "-p", "tracing_demo", "--bins").stderr[-600:] or "tracing build ok")
    once("trace_basic", "tracing_demo", "cargo run -p tracing_demo")
    once("trace_configured", "configured", "cargo run -p tracing_demo --bin configured")
    once("trace_json", "json", "cargo run -p tracing_demo --bin json")
    lines = []
    for level in ["", "warn", "debug"]:
        lines.append(f"$ RUST_LOG={level} cargo run -p tracing_demo --bin env_level" if level else
                     "$ cargo run -p tracing_demo --bin env_level   (RUST_LOG not set)")
        lines += run("env_level", env={"RUST_LOG": level} if level else None)
    save("trace_env", lines)
    once("trace_spans", "spans", "cargo run -p tracing_demo --bin spans")


# ------------------------------------------------------------------------------------------------ 3.14 database
INITIAL = """-- Create a messages table
CREATE TABLE IF NOT EXISTS messages
(
    id          INTEGER PRIMARY KEY NOT NULL,
    message     TEXT                NOT NULL
);

--- Insert some test messages
INSERT INTO messages (id, message) VALUES (1, 'Hello World!');
INSERT INTO messages (id, message) VALUES (2, 'Hello Galaxy!');
INSERT INTO messages (id, message) VALUES (3, 'Hello Universe!');
"""
MORE = """INSERT INTO messages (id, message) VALUES (4, 'Another Message');
INSERT INTO messages (id, message) VALUES (5, 'Yet Another Message');
INSERT INTO messages (id, message) VALUES (6, 'Messages Never End');
"""


def stamp_free(lines):  # migration file names carry the creation time: keep them, they are real
    return lines


def database_part():
    D = WS / "database"
    for f in D.glob("hello_db.db*"):
        f.unlink()
    shutil.rmtree(D / "migrations", ignore_errors=True)
    steps = ["$ sqlx database create"] + shell("sqlx database create", D)
    steps += ["$ dir /b", *sorted(p.name for p in D.iterdir() if p.name not in ("src", "target"))]
    steps += ["$ sqlx migrate add initial"] + shell("sqlx migrate add initial", D)
    save("db_setup", steps)
    initial = next((D / "migrations").glob("*_initial.sql"))
    initial.write_text(INITIAL, encoding="utf-8")
    save("db_migrate_run", ["$ sqlx migrate run"] + shell("sqlx migrate run", D)
         + ["$ dir /b", *sorted(p.name for p in D.iterdir() if p.name not in ("src", "target", "migrations"))])

    print(cargo("build", "-q", "-p", "database", "--bin", "by_hand", "--bin", "from_row", "--bin", "stream",
                "--bin", "bind_wrong", "--bin", "traced").stderr[-600:] or "database bins ok")
    once("db_by_hand", "by_hand", "cargo run -p database --bin by_hand", D)
    once("db_from_row", "from_row", "cargo run -p database --bin from_row", D)
    once("db_stream", "stream", "cargo run -p database --bin stream", D)

    # second migration, NOT run by hand: the program runs it (sqlx::migrate! reads the folder when compiling)
    out = ["$ sqlx migrate add more_messages"] + shell("sqlx migrate add more_messages", D)
    more = next((D / "migrations").glob("*_more_messages.sql"))
    more.write_text(MORE, encoding="utf-8")
    save("db_migrate_add", out)
    print(cargo("build", "-q", "-p", "database", "--bin", "database").stderr[-600:] or "database main ok")
    lines = ["$ cargo run -p database   (first run: runs the new migration, updates message 4)"]
    lines += run("database", D)
    lines += ["$ cargo run -p database   (second run: nothing new to migrate)"] + run("database", D)
    save("db_main", lines)
    save("db_migrate_info", ["$ sqlx migrate info"] + shell("sqlx migrate info", D))
    once("db_bind_wrong", "bind_wrong", "cargo run -p database --bin bind_wrong", D)
    lines = ["$ cargo run -p database --bin traced   (RUST_LOG not set)"] + run("traced", D)
    dbg = [TS.sub("<time>", l) for l in run("traced", D, {"RUST_LOG": "debug"})]
    lines += ["$ RUST_LOG=debug cargo run -p database --bin traced"] + dbg
    save("db_traced", lines)
    save("db_files", ["$ dir /b   (after the programs ran)",
                      *sorted(p.name for p in D.iterdir() if p.name not in ("src", "target", "migrations"))])


# ------------------------------------------------------------------------------------------------ servers
import socket
import urllib.error
import urllib.request


class Server:
    """Start a server exe, wait for its port, collect what it prints, stop it at the end."""

    def __init__(self, exe, cwd, port=3000):
        e = dict(os.environ)
        e.pop("RUST_LOG", None)
        self.p = subprocess.Popen([str(DEBUG / f"{exe}.exe")], cwd=cwd, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", env=e)
        self.lines = []
        threading.Thread(target=self._read, daemon=True).start()
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
                break
            except OSError:
                if self.p.poll() is not None:
                    break
                time.sleep(0.1)

    def _read(self):
        for l in self.p.stdout:
            self.lines.append(clean(l.rstrip()))

    def stop(self):
        if self.p.poll() is None:
            self.p.kill()
        self.p.wait()
        time.sleep(0.2)
        return self.lines


HDRS = {}


def multipart(fields):
    """fields: (name, filename or None, bytes). Builds the body a browser form sends."""
    b = "----yardform"
    crlf = b"\r\n"
    body = b""
    for name, fname, data in fields:
        disp = f'Content-Disposition: form-data; name="{name}"' + (f'; filename="{fname}"' if fname else "")
        body += f"--{b}".encode() + crlf + disp.encode() + crlf
        if fname:
            body += b"Content-Type: image/jpeg" + crlf
        body += crlf + data + crlf
    body += f"--{b}--".encode() + crlf
    return body, {"Content-Type": f"multipart/form-data; boundary={b}"}


def http(method, path, data=None, headers=None, port=3000, show_body=True, limit=600, show=()):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            status, ctype, body = r.status, r.headers.get("content-type"), r.read()
            HDRS.clear(); HDRS.update({k.lower(): v for k, v in r.headers.items()})
    except urllib.error.HTTPError as e:
        status, ctype, body = e.code, e.headers.get("content-type"), e.read()
        HDRS.clear(); HDRS.update({k.lower(): v for k, v in e.headers.items()})
    except Exception as e:  # noqa: BLE001
        return [f"> {method} {path}", f"  no answer: {e.__class__.__name__}: {e}"]
    out = [f"> {method} {path}", f"  {status}  content-type: {ctype}  ({len(body)} bytes)"]
    for h in show:
        out.append(f"  {h}: {HDRS.get(h)}")
    if show_body:
        text = body.decode("utf-8", "replace").strip()
        if len(text) > limit:
            text = text[:limit] + " ..."
        out += ["  " + l for l in text.splitlines()]
    return out


# ------------------------------------------------------------------------------------------------ 3.15 axum
def web_part():
    print(cargo("build", "-q", "-p", "hello_web").stderr[-600:] or "hello_web ok")
    srv = Server("hello_web", WS / "hello_web")
    talk = []
    for path in ["/text", "/html", "/included", "/", "/json"]:
        talk += http("GET", path, limit=95, show_body=path != "/")  # "/" sends the same page as /included
    talk += http("POST", "/post", data=b"")
    talk += http("GET", "/nothing-here")
    printed = srv.stop()
    save("web_hello", ["$ cargo run -p hello_web   (the server prints:)"] + printed
         + ["", "(the browser's side, asked by this runner:)"] + talk)
    compile_stop("web_old_server", ["build", "-p", "corners", "--bin", "old_server"],
                 "cargo run -p corners --bin old_server")


# ------------------------------------------------------------------------------------------------ 3.16 thumbnails
def thumbs_part():
    t = WS / "thumbs"
    print(cargo("build", "-q", "-p", "thumbs", "--bins").stderr[-600:] or "thumbs ok")
    for f in t.glob("images.db*"):
        f.unlink()
    shutil.rmtree(t / "images", ignore_errors=True)
    shutil.rmtree(t / "samples", ignore_errors=True)
    dims = lambda *files: shell(f'"{DEBUG / "dims.exe"}" ' + " ".join(files), t)
    ls = lambda: ["$ dir images"] + sorted(p.name for p in (t / "images").glob("*")) if (t / "images").exists()         else ["$ dir images", "(no images folder)"]
    samples = ["$ cargo run -p thumbs --bin make_jpegs"] + run("make_jpegs", t)
    save("thumbs_samples", samples)

    srv = Server("thumbs", t)
    nodb = ["$ cargo run -p thumbs   (before sqlx database create)"] + srv.stop()
    save("thumbs_nodb", nodb)
    created = ["$ sqlx database create"] + shell("sqlx database create", t)
    created += ["$ dir images.db*"] + sorted(p.name for p in t.glob("images.db*"))
    save("thumbs_dbcreate", created)

    srv = Server("count_server", t)
    count0 = ["$ cargo run -p thumbs --bin count_server   (empty table)"] + http("GET", "/")
    srv.stop()

    # the video's first uploader: print each field, answer Ok
    truck_jpg = (t / "samples" / "red_truck.jpg").read_bytes()
    big = (t / "samples" / "big_plate.jpg").read_bytes()
    echo = []
    for exe in ["upload_echo", "upload_limit"]:
        srv = Server(exe, t)
        for name, data in [("red_truck.jpg", truck_jpg), ("big_plate.jpg", big)]:
            body, hdr = multipart([("tags", None, b"red truck"), ("image", name, data)])
            n = len(srv.lines)
            echo += [f"(upload {name}, {len(data)} bytes, to {exe})"] + http("POST", "/upload", data=body, headers=hdr)
            time.sleep(0.4)
            echo += ["  (the server prints:)"] + ["  " + l for l in srv.lines[n:] if l.strip()]
        srv.stop()
        echo.append("")
    save("thumbs_echo", echo)

    srv = Server("thumbs", t)
    talk = http("GET", "/", limit=120)
    talk += http("GET", "/images")
    for tags, name in [("red truck", "red_truck.jpg"), ("yellow bus", "yellow_bus.jpg"), ("blue car", "blue_car.jpg")]:
        body, hdr = multipart([("tags", None, tags.encode()), ("image", name, (t / "samples" / name).read_bytes())])
        talk += [f"(upload {name}, tags '{tags}', {len(body)} bytes of form)"]
        talk += http("POST", "/upload", data=body, headers=hdr, limit=40)
    time.sleep(1.5)
    talk += http("GET", "/images")
    talk += http("POST", "/search", data=b"tags=truck", headers={"Content-Type": "application/x-www-form-urlencoded"},
                 limit=10_000)
    talk += http("GET", "/thumb/1", show_body=False, show=("content-disposition",))
    talk += http("GET", "/image/1", show_body=False, show=("content-disposition",))
    save("thumbs_run", ["$ cargo run -p thumbs   (the server prints:)"] + list(srv.lines)
         + ["", "(the browser's side, asked by this runner:)"] + talk)
    files = ls() + [""] + ["$ cargo run -p thumbs --bin dims images/*"] + dims(
        *[f"images/{p.name}" for p in sorted((t / "images").glob("*.jpg"))])
    save("thumbs_files", files)

    # corner: ask for the thumbnail at once, while spawn_blocking may still be shrinking it
    body, hdr = multipart([("tags", None, b"red truck again"), ("image", "red_truck.jpg", truck_jpg)])
    n = len(srv.lines)
    race = ["(upload red_truck.jpg again, then ask for its thumbnail at once)"]
    race += http("POST", "/upload", data=body, headers=hdr, show_body=False)
    race += http("GET", "/thumb/4", show_body=False)
    time.sleep(1.5)
    race += ["", "(the server prints:)"] + srv.lines[n:]
    race += ["", "(1.5 s later)"] + http("GET", "/thumb/4", show_body=False)
    save("thumbs_race", race)

    # corner: a picture id that is not there
    n = len(srv.lines)
    miss = http("GET", "/image/99", show_body=False)
    time.sleep(0.5)
    miss += ["", "(the server prints:)"] + srv.lines[n:]
    miss += ["", "(and the next customer?)"] + http("GET", "/images")
    # corner: a photo heavier than the default 2 MB body limit
    body, hdr = multipart([("tags", None, b"big plate"), ("image", "big_plate.jpg", big)])
    n = len(srv.lines)
    heavy = [f"(upload big_plate.jpg, {len(big)} bytes)"] + http("POST", "/upload", data=body, headers=hdr, limit=200)
    time.sleep(0.5)
    heavy += ["", "(the server prints:)"] + srv.lines[n:]
    srv.stop()
    save("thumbs_missing", miss)
    save("thumbs_heavy", heavy)

    # restart after a lost thumbnail: fill_missing_thumbnails at start-up
    (t / "images" / "2_thumb.jpg").unlink()
    refill = ["(2_thumb.jpg deleted, server stopped)"] + ls()
    srv = Server("thumbs", t)
    refill += ["", "$ cargo run -p thumbs   (the server prints:)"] + list(srv.lines) + [""] + ls()
    refill += [""] + http("GET", "/thumb/2", show_body=False)
    srv.stop()
    save("thumbs_refill", refill)

    srv = Server("count_server", t)
    count0 += ["", "$ cargo run -p thumbs --bin count_server   (after the uploads)"] + http("GET", "/")
    srv.stop()
    save("thumbs_count", count0)
    compile_stop("thumbs_extractor_order", ["build", "-p", "corners", "--bin", "extractor_order"],
                 "cargo run -p corners --bin extractor_order", max_lines=6)

    # corner: the 0.6 route spelling in axum 0.8
    r = subprocess.run([str(DEBUG / "old_route.exe")], cwd=WS, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=20)
    save("thumbs_old_route", ["$ cargo run -p corners --bin old_route"] + clean(r.stdout + r.stderr).rstrip().splitlines()
         + [f"(exit code {r.returncode})"])


PARTS = {"tracing": tracing_part, "database": database_part, "web": web_part, "thumbs": thumbs_part}

if __name__ == "__main__":
    for part in (sys.argv[1:] or list(PARTS)):
        PARTS[part]()
