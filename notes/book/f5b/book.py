"""The Records Room: Book 14. Foundations Module 5, lessons 5.5-5.8 (collector id, web service Mk 1, web server,
less bandwidth) plus the Module 5 review, its quiz, the Full Final Review and the Foundations final exam.

Source: the captured videos 2.5.6-2.5.9 and the two review PDFs (every detail in notes.md). The code in code/ws is
written from the videos' description. Every output box is a real run: python notes/book/f5b/code/ws_run.py.
Build: python notes/book/f5b/book.py
"""
import html
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, cross, svg, text, tick, truck  # noqa: E402

b = Book("The Records Room - Foundations 5.5-5.8", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "14_foundations_5_records_room.pdf"


def k(s):
    return f"<code>{E(s)}</code>"


def filebox(label, rel, keep=None):
    rows = (HERE / "code" / rel).read_text(encoding="utf-8").rstrip("\n").splitlines()
    if keep:
        rows = rows[keep[0] - 1:keep[1]]
    return f'<div class="lbl">{E(label)}</div><div class="code">{E(chr(10).join(rows))}</div>'


def src(rel, keep=None):
    return filebox(f"WRITTEN ({rel})", "ws/" + rel, keep)


def outbox(name, label="THE MACHINE SAYS (real run)", first=None, last=None):
    rows = b.out_text(name).splitlines()
    if first or last:
        rows = rows[(first or 1) - 1:last]
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(chr(10).join(rows))}</div>'


def gate_says(name):
    return outbox(name, "THE GATEKEEPER SAYS (real build)")


def shot(name, caption, width="100%"):
    return (f'<div class="lbl">{E(caption)}</div>'
            f'<img src="code/{name}" style="width:{width}; border:1.5px solid #000; filter: grayscale(1);">')


def panel(title, txt="", *blocks, after=""):
    s = f'<div class="scene"><h3>{E(title)}</h3>'
    if txt:
        s += f"<p>{txt}</p>"
    s += "".join(blocks)
    if after:
        s += f"<p>{after}</p>"
    b.raw(s + "</div>")


def chap(n, title, video, story):
    b.chapter(f"The Records Room · Chapter {n}", title, video, story)


def side(title, sub, story):
    b.raw(f'<div class="chap"><div class="num">{E(sub)}</div><h1>{E(title)}</h1><p class="story">{E(story)}</p></div>')


# ---- drawings: huts with name plates, the records room, the window, envelopes ---------------------------------
def hut(x, y, lab="", plate=""):
    s = (f'<path d="M{x},{y + 30} L{x + 35},{y} L{x + 70},{y + 30} Z" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<rect x="{x + 6}" y="{y + 30}" width="58" height="40" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<rect x="{x + 27}" y="{y + 46}" width="16" height="24" fill="#ccc" stroke="#000" stroke-width="1.5"/>')
    if plate:
        s += (f'<rect x="{x + 8}" y="{y + 33}" width="54" height="12" fill="#000"/>'
              + text(x + 35, y + 42, plate, 9, mono=True, fill="#fff"))
    return s + (text(x + 35, y + 88, lab, 11) if lab else "")


def cabinet(x, y, w=110, h=120, lab="records room"):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="2.4"/>'
    for i in range(4):
        yy = y + 8 + i * (h - 16) / 4
        s += f'<rect x="{x + 8}" y="{yy}" width="{w - 16}" height="{(h - 16) / 4 - 6}" fill="#fff" stroke="#000" stroke-width="1.5"/>'
        s += f'<rect x="{x + w / 2 - 12}" y="{yy + 8}" width="24" height="6" fill="#000"/>'
    return s + text(x + w / 2, y + h + 18, lab, 12, weight="bold")


def window(x, y, w=170, h=120, lab="the window"):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="2.4"/>'
         f'<line x1="{x}" y1="{y + 18}" x2="{x + w}" y2="{y + 18}" stroke="#000" stroke-width="1.5"/>')
    pts = " ".join(f"{x + 12 + i * (w - 24) / 9},{y + h - 20 - [10, 14, 12, 30, 16, 18, 15, 52, 20, 17][i]}" for i in range(10))
    s += f'<polyline points="{pts}" fill="none" stroke="#000" stroke-width="2"/>'
    return s + text(x + w / 2, y + h + 18, lab, 12, weight="bold")


def envelope(x, y, w=46, h=30, lab=""):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<path d="M{x},{y} L{x + w / 2},{y + h * 0.55} L{x + w},{y}" fill="none" stroke="#000" stroke-width="1.5"/>')
    return s + (text(x + w / 2, y + h + 14, lab, 11) if lab else "")


def bar(x, y, cells, h=40):  # (label, width) per field
    s, cx = "", x
    for lab, w in cells:
        s += f'<rect x="{cx}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="2"/>'
        s += text(cx + w / 2, y + h / 2 + 5, lab, 11, weight="bold")
        cx += w
    return s


# real numbers from the runs
UUID_ID = re.search(r"collector id (\d+)", b.out_text("uuid")).group(1)
CMP = re.findall(r"JSON frame (\d+) bytes, bincode frame (\d+) bytes", b.out_text("compare"))
SIZES = dict(re.findall(r"(\w+)\.exe\s+([\d,]+) bytes", b.out_text("size")))
API = b.out_text("web_api")
N_ALL = re.search(r"/api/all\s+\((\d+) rows", API).group(1)
N_ONE = re.search(r"\((\d+) rows; first 2 shown\)", API).group(1)

b.raw("<style>.out { overflow-wrap: anywhere; } .scene { break-inside: avoid; } img { display: block; margin: 4px 0 10px; }</style>")

# ============================================================================== COVER
b.cover("The Records Room",
        "Every hut gets a name, the office keeps every envelope in a cabinet, a window shows the trend, and the "
        "envelopes shrink (Ultimate Rust Foundations, Module 5, lessons 5.5 to 5.8, and the final reviews)",
        svg(700, 300,
            hut(10, 30, "", "A"), hut(10, 160, "", "B"),
            truck(100, 50, 0.6, ""), envelope(118, 22, 36, 24), truck(100, 180, 0.6, ""), envelope(118, 152, 36, 24),
            arrow(205, 80, 285, 120), arrow(205, 210, 285, 160),
            cabinet(290, 80, 110, 120), arrow(400, 140, 470, 140, "JSON", ly=132),
            window(480, 80, 200, 120, "the window"),
            text(350, 285, "named, stored, shown: the capstone complete", 13, italic=True)),
        "Black and white, for printing. Every box marked real run was printed by the machine.")

b.raw('<div class="chap"><div class="num">Before the doors open</div><h1>How to read this story</h1>'
      "<p class=\"story\">The Courier Run ended with huts that read their meters, vans that queue and retry, and an "
      "office that opens every envelope and then forgets it. 'Half the plan,' the Old Mechanic had said. This story is "
      "the other half, lessons 5.5 to 5.8, and the end of Ultimate Rust Foundations: after it come only the two "
      "reviews and the two tests, which are yours. The code is written from what the videos describe, and every "
      "output was printed on this PC.</p></div>")
b.table(["In the story", "In Rust", PLC], [
    ["the name plate on each hut", "a UUID v4 as the collector id, kept in a file", "the station address of a node"],
    ["the records room, its cabinet", "SQLite through sqlx, one table timeseries", "the historian database"],
    ["the cabinet's drawer plan", "a migration: CREATE TABLE", "the tag database layout"],
    ["the clerk who files every envelope", "an INSERT per reading in the connection's task", "the logger task"],
    ["the enquiry desk", "Axum JSON endpoints, the REST API", "an OPC UA read service"],
    ["the window on the street", "two HTML pages with graphs (ECharts)", "the HMI trend screen"],
    ["the smaller envelope", "bincode instead of JSON: 56 bytes", "a packed binary telegram instead of text"],
])

# ============================================================================== CH 1  5.5
chap(1, "Every hut gets a name", "video 2.5.6 · 5.5 Setting the Collector ID (5:09)",
     "Arun lifted an envelope from the office tray. 'Hut zero,' he read. He lifted another. 'Hut zero.' Every "
     "envelope from every hut said the same. 'So whose meter is this?' The Old Mechanic nodded. 'Readings with no "
     "owner. In a database that is a disaster, and the customers will not be happy.'")
b.p("The id field was always there: a " + k("u128") + ", picked in the protocol because a UUID is 128 bits, big and "
    "random, and almost never repeats. Now the collector fills it in. The uuid crate goes into the collector with two "
    "features: " + k("v4") + " (random UUIDs, the manual's choice) and " + k("fast-rng") + " (a quick random source; "
    "heavy, and on a very small device you may want to drop it).")
panel("The name plate, made once and kept", "Pasted from the crate's docs and extended: if the file " + k("uuid")
      + " is in the collector's folder, read it and parse it; if not, make a new random id, write it down, use it. "
      "File there, use it; not there, create it and save it for next time.",
      src("collector/src/lib.rs", (45, 57)))
panel("Main asks for its name first", "First thing in main (which also tests it), then the reading thread gets the "
      "id as well as the transmitter.", src("collector/src/main.rs", (28, 32)),
      after="Inside the reading thread the struct is filled with " + k("collector_id,") + " alone: when a variable has "
            "the field's name, Rust lets you write it once (field init shorthand).")
panel("Two starts in the same folder", "Not in the video: the collector started twice, no server, stopped after 2 s "
      "each time.", outbox("uuid"),
      after=f"The second start reads the plate the first one made: {UUID_ID[:4]}...{UUID_ID[-4:]} both times. A "
            "restarted hut keeps its name, so its readings stay together. The file holds the number as 38 decimal "
            "digits; the office will turn it back into the familiar dashed form.")
b.raw(svg(700, 120,
          hut(20, 10, "first start", "new"), arrow(100, 45, 220, 45, "write uuid", ly=37),
          box(225, 22, 150, 46, ["file: uuid", UUID_ID[:10] + "..."], size=11, bold_first=True, mono=True),
          arrow(375, 45, 495, 45, "read uuid", ly=37), hut(500, 10, "every later start", "same")))
b.mentor("A device that changes its name on every restart is a new device every time. Make the name once, keep it.")
b.mentor("Like the node address on a Profibus or Modbus station: set once at commissioning, the same after every "
         "power cycle, and the master knows whose data it is.", PLC)

# ============================================================================== CH 2  5.6
chap(2, "The records room", "video 2.5.7 · 5.6 Web Service Mk 1 (27:31)",
     "Until now the office opened each envelope, read it aloud and threw it away. 'Tomorrow somebody will ask what "
     "hut B did last Tuesday,' said the Old Mechanic, and he rolled in a cabinet. 'Everything gets filed. Then we "
     "open an enquiry desk.' Arun recognised the cabinet: it was sqlx and SQLite from the front office.")
panel("The cabinet's drawer plan", "A " + k(".env") + " in the server's folder names the database file. "
      + k("sqlx database create") + " makes it (and proves the address is read), " + k("sqlx migrate add initial")
      + " makes the migrations folder and an empty first file. Simple SQL is good SQL:",
      filebox("WRITTEN (server/migrations/..._initial.sql)", "ws/server/migrations/20261209080919_initial.sql"),
      outbox("db_setup"),
      after="Roughly the protocol's fields. The id is synthetic: it means nothing, it only numbers the rows. He sees "
            "the shared-memory and write-ahead files appear; here only " + k("collection.db") + " is there, as in "
            "the front office. A time-series store (InfluxDB, a Postgres extension) would suit readings better; on "
            "one PC this is fine.")
panel("The office opens the cabinet", "dotenvy reads the " + k(".env") + ", the URL comes from the environment, "
      "and a pool of connections opens. The pool is made to be cloned: one clone to the collectors' door, the "
      "original to Axum.", src("server/src/main.rs", (8, 16)),
      after="If the pool ever runs out of connections, the next caller waits: the office paces itself. With a flood "
            "of data, make sure the database keeps up. " + k("Pool<Sqlite>") + " and " + k("SqlitePool")
            + " are the same type under two names.")
panel("The clerk files every envelope", "Each connection gets its own clone of the pool. The decoded envelope is "
      "matched (one arm for now, but it pulls out every field), the u128 becomes the dashed UUID text, and one INSERT "
      "files it.", src("server/src/collector.rs", (26, 47)),
      after="Not in the video: the two memory numbers are " + k("u64") + "; SQLite's integers are signed 64-bit, so "
            "they are bound " + k("as i64") + ". 32 GB fits with room to spare.")
b.p("Then the server, then the collectors: the database file changes at once, a " + k("uuid") + " file appears, no "
    "SQL errors. He adds a rule of the road on the way: never press up-arrow and Enter without reading what is on the "
    "screen; he had just run the wrong thing.")
panel("Two huts, one office, 27 seconds", "Not in the video: two collectors in two empty folders, so two names.",
      outbox("web_run", first=1, last=14),
      after="Each hut prints its new name, each reading arrives as 56 bytes (chapter 4 explains the size) on its own "
            "short connection, and every one is filed.")
b.raw(svg(700, 190,
          hut(10, 5, "", "A"), hut(10, 95, "", "B"), arrow(85, 45, 200, 70), arrow(85, 135, 200, 85),
          box(205, 45, 120, 60, ["the clerk", "decode, INSERT"], size=12, bold_first=True),
          arrow(325, 75, 400, 75), cabinet(405, 15, 100, 110, "timeseries"),
          arrow(505, 75, 575, 75, "SELECT", ly=67),
          box(580, 45, 110, 60, ["enquiry desk", "Axum, JSON"], size=12, bold_first=True)))
b.p("The enquiry desk is Axum in the same program: after the collectors' door is spawned, a Router with routes, the "
    "same pool given to it with " + k(".layer(Extension(pool))") + ", bind, serve. One program, two services, one "
    "pool shared by both. Add more services the same way.")
panel("The desk's first answer: print it all on the console", "Each row read as a stream and awaited one by one, a "
      "good async citizen: other collectors are not stopped while a big table is read. The row type mirrors the "
      "table.", src("server/src/api.rs", (6, 23)),
      after=k("futures::TryStreamExt") + " gives " + k("try_next") + " ('one of the holes in my memory: I can never "
            "spell that'). The browser shows nothing: the rows go to the server's console.")
panel("What the console printed", "", outbox("web_run", "THE MACHINE SAYS (real run; the server's console)", 25, 27),
      after=f"{N_ALL} rows. He saw a CPU spike from the printing that disturbed his recording. Not for production: "
            "millions of rows.")
panel("The desk answers in JSON", "serde with derive goes into the server (serde_json is not needed: Axum does it), "
      "the row type derives Serialize, and the handler returns the rows. Simpler, with " + k("fetch_all") + ":",
      src("server/src/api.rs", (25, 32)))
panel("Which huts exist, and one hut's history", "Each collector once, with when it was last seen; and one "
      "collector's readings, oldest first, the id taken from the URL by Axum's " + k("Path") + " extractor.",
      src("server/src/api.rs", (34, 57)), src("server/src/main.rs", (19, 26)),
      after="His route is " + k("/api/collector/:uuid") + "; axum 0.8 writes " + k("{uuid}") + " (the old form "
            "panics at start-up). Rust-analyzer offered him the wrong " + k("Path") + ": the build named the right "
            "one, " + k("axum::extract::Path") + ". 'Rust is smarter than rust-analyzer.' My collectors SQL uses "
            + k("GROUP BY") + " with " + k("MAX") + ".")
panel("Asking the desk", "Copy a name from the first answer, paste it into the second:", outbox("web_api", first=1, last=31),
      after=f"Two huts with their last-seen time; hut c5a0... has {N_ONE} readings, filed in order. The whole desk "
            f"(/api/all) gives {N_ALL}. Nothing in this chapter was new: Module 3's pieces, put to work.")
b.mentor("Store first, show second. A reading you did not keep cannot be asked about.")
b.mentor("A historian: the logger writes every tag sample with a timestamp and a source, and any client asks it "
         "for one tag's trend between two times.", PLC)

# ============================================================================== CH 3  5.7
chap(3, "The window", "video 2.5.8 · 5.7 Web Server (11:09)",
     "The enquiry desk answered in JSON, which suits machines. 'People want a window,' said the Old Mechanic. 'A list "
     "of huts, and for each hut a line going up and down.' He was honest about it: 'I am not the greatest HTML "
     "author.'")
b.p("One server, three jobs in one Tokio program: the collectors' TCP door, a JSON service, and now a website for "
    "people. Two handlers read an HTML file from disk and return it as " + k("Html") + ".")
panel("The window frames", "", src("server/src/web.rs"),
      after="Read on every request, so an edit to the page shows at the next reload, no rebuild and no restart. The "
            "name of the hut is not taken out in Rust: the page's JavaScript reads it from the address and asks the "
            "desk.")
b.p("His pages come from a Bootstrap example, with a little jQuery ('old school') and Apache ECharts from a CDN "
    "with its integrity hash. Mine are plain HTML and JavaScript with ECharts from a CDN: the same job, fewer parts. "
    "JavaScript counts time in Unix seconds too (times 1000), so last-seen turns straight into local time.")
panel("The list of huts", "", shot("web_index.png", "THE MACHINE SHOWS (real screenshot, headless Edge)"))
panel("One hut's window", "Two graphs and the newest raw rows:",
      shot("web_collector.png", "THE MACHINE SHOWS (real screenshot, headless Edge)", "86%"),
      after="The jump at the end of the CPU line is Edge itself starting up to take this picture; his graph jumped "
            "while he compiled.")
panel("How big is it all?", "Release builds, no size settings:", outbox("size"),
      after=f"'Your binary is less than a megabyte': the collector is {SIZES['collector']} bytes. The server, with "
            f"tokio, sqlx and Axum inside, is {SIZES['server']}.")
b.raw(svg(700, 130,
          hut(10, 20, "collector", "A"), arrow(90, 55, 165, 55),
          box(170, 25, 105, 60, ["TCP door", "tokio"], size=12, bold_first=True), arrow(275, 55, 330, 55),
          cabinet(335, 15, 80, 85, "SQLite"), arrow(415, 55, 470, 55),
          box(475, 25, 95, 60, ["REST", "JSON"], size=12, bold_first=True), arrow(570, 55, 610, 55),
          window(615, 15, 80, 85, "pages")))
b.p("The capstone, summed up: a collector with threads, a channel, a queue and retries; a very small ingestor into a "
    "database; a JSON web service; a front end in JavaScript that calls it; graphs. The course offers extras "
    "afterwards (telling a collector what to do: two-way traffic, messier), but the project is complete.")
b.mentor("Rust behind, the browser in front: the server only hands out data, the page draws it.")
b.mentor("The SCADA trend screen: the historian holds the samples, the HMI page asks for one tag and draws the "
         "line.", PLC)

# ============================================================================== CH 4  5.8
chap(4, "Smaller envelopes", "video 2.5.9 · 5.8 Let's Use Less Bandwidth (6:53)",
     "Arun weighed an envelope from the Courier Run: about 130 bytes, most of it the names of the fields written out "
     "in words. 'Text is expensive,' said the Old Mechanic. 'The number 12345 is five letters as text, and fits in "
     "a few bytes as a number. Write numbers as numbers.'")
b.p("bincode plugs into serde like serde_json does: serde does not care about the format as long as there is a "
    "plug-in for it. The change is in one place, the shared library, because both sides use it.")
panel("The library's ingredients", "bincode with the feature i128 (not on by default, and the id is a u128); "
      "serde_json commented out, because nobody uses JSON on the wire now.", src("shared_data/Cargo.toml", (6, 10)))
panel("Two lines change", "The payload is now " + k("bincode::serialize") + " (renamed from json_bytes, so the "
      "name is not tied to a format), and the office reads it back with " + k("bincode::deserialize") + ". The "
      "envelope around it does not change.",
      src("shared_data/src/lib.rs", (35, 49)), src("shared_data/src/lib.rs", (64, 64)),
      outbox("sd_test"),
      after="The round-trip test from the Courier Run still passes. Rebuild both sides, run: " + k("Encoded 56 bytes")
            + ", every time, because every type is written in its exact size.")
panel("Where the 56 bytes go", "Not in the video: the test's envelope opened field by field.", outbox("sd_frame"),
      after="12 bytes of header, 40 of payload, 4 of seal. The enum variant takes 4 bytes, the id 16, the two memory "
            "numbers 8 each, the CPU 4. Look at 1234: in our header it is [4, 210], big-endian; inside bincode's "
            "payload it is [210, 4, ...], little-endian. Two byte orders in one envelope, each side's choice.")
b.raw(svg(700, 90,
          bar(10, 20, [("header 12", 120), ("variant 4", 60), ("collector id 16", 190), ("total 8", 95),
                       ("used 8", 95), ("cpu 4", 60), ("crc 4", 60)]),
          text(350, 80, "56 bytes, every reading, whatever the numbers", 12, italic=True)))
panel("JSON against bincode, same reading", "Not in the video: one reading from the unit test, one with a real id "
      "and real memory numbers.", src("compare/src/main.rs", (14, 18)), outbox("compare", first=1, last=3),
      after=f"The test's reading: {CMP[0][0]} bytes as JSON, {CMP[0][1]} as bincode. A real one: {CMP[1][0]} as JSON "
            "(the u128 alone is up to 39 digits of text), still 56 as bincode. His 'about 130' had id 0. He calls "
            "it almost 100 bytes saved per message.")
panel("What cargo add picks today", "Not in the video: asking for the newest bincode.", gate_says("cr_bincode3"),
      after="bincode 3.0.0 is a single line that refuses to build. Its README says development stopped after a "
            "doxxing and harassment incident, and points to other crates (wincode, postcard, rkyv). This book uses "
            "bincode 1.3.3, the version with the video's API; a new project should pick one of the others.")
b.p("His conviction: if you can use a binary protocol, do. Bandwidth is finite and some places have very little of "
    "it; Rust makes changing the format easy, and it saves other people's bandwidth and your data-centre bill.")
b.mentor("Text for people, bytes for machines. Change it in the shared library and both ends change together.")
b.mentor("Why fieldbus telegrams are binary: a REAL is 4 bytes on Profinet, not a string of digits. Same reason, "
         "smaller frames, fixed sizes.", PLC)

# ============================================================================== SIDE PAGES
side("The Module 5 review and its quiz", "Side page · items 2.5.10 and 2.5.11",
     "A 9-page PDF closes the module: one page per lesson from 5.0 to 5.8, each with a short summary, key concepts "
     "and key takeaways. It holds nothing the four chapters above and the Courier Run do not; it spells bincode "
     "'Bin Code' and Tokio 'Tokyo'. The quiz after it was not opened: it is yours.")
b.table(["Lesson", "One line", "Book"], [
    ["5.0 Planning", "collectors, ingestor, database, web service", "13 ch 1"],
    ["5.1 Shared data", "the envelope: magic, version, time, size, payload, CRC", "13 ch 2"],
    ["5.2 Collector Mk 1", "a reader thread, a channel, a sender", "13 ch 3"],
    ["5.3 Server Mk 1", "tokio, one task per connection", "13 ch 4"],
    ["5.4 Errors in the collector", "thiserror, a queue, one connection per batch", "13 ch 5"],
    ["5.5 Collector id", "UUID v4, kept in a file", "14 ch 1"],
    ["5.6 Web service", "SQLite, migrations, Axum JSON endpoints", "14 ch 2"],
    ["5.7 Web server", "HTML pages read from disk, graphs", "14 ch 3"],
    ["5.8 Less bandwidth", "bincode: 56 bytes a reading", "14 ch 4"],
])
side("The Full Final Review and the final exam", "Side page · items 2.6.1 and 2.6.2",
     "The last item before the exam is a 72-page PDF: the five module reviews joined in one file. It is the index of "
     "everything Ultimate Rust Foundations taught, and this series of books already tells all of it. The final exam "
     "after it was not opened: it is yours.")
b.table(["Module", "PDF pages", "Told in books"], [
    ["1 Getting Started (setup, workspaces, the CLI login app)", "1-15", "3, 4"],
    ["2 Fearless System Thread Concurrency", "16-36", "5, 6"],
    ["3 Async/Await Concurrency", "37-53", "7, 8, 9"],
    ["4 Memory & Resource Management", "54-63", "10, 11, 12"],
    ["5 Build a Network Service", "64-72", "13, 14"],
])

# ============================================================================== ROAD TODAY
b.raw('<div class="chap"><div class="num">Notes from the road</div><h1>Where today\'s road differs from the video</h1></div>')
b.table(["In the video", "Today (Rust 1.96, edition 2024, this PC)", "Ch"], [
    ["uuid with v4 + fast-rng", "uuid 1, same features; the id file holds 38 decimal digits and survives a restart", "1"],
    ["the sqlx version of the curriculum", "sqlx 0.8 in the server, sqlx-cli 0.9.0 on the command line", "2"],
    ["shared-memory and WAL files appear", "only collection.db after create + migrate", "2"],
    ["binds the u64 memory numbers", "bound as i64: SQLite's integers are signed 64-bit", "2"],
    [k("/api/collector/:uuid"), k("/api/collector/{uuid}") + " in axum 0.8 (the old form panics at start-up)", "2"],
    ["Bootstrap, jQuery, ECharts", "plain HTML and JavaScript, ECharts 5 from a CDN", "3"],
    ["binary less than a megabyte", f"collector {SIZES['collector']} bytes, server {SIZES['server']} (release)", "3"],
    ["cargo add bincode", "3.0.0 is a compile_error! stub; bincode 1.3.3 used, 56 bytes as in the video", "4"],
    ["about 130 bytes as JSON", f"{CMP[0][0]} with the test's small id, {CMP[1][0]} with a real UUID", "4"],
])

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">End of the run</div><h1>What the yard knows now</h1>'
      "<p class=\"story\">Night. Two huts were still reading, each under its own name; the clerk filed every "
      "envelope; the window drew two lines. 'That is the whole plan,' said the Old Mechanic, 'and the whole of "
      "Foundations: threads, async, memory, and one service that uses them all.' He handed Arun two sealed papers. "
      "'The quiz and the final exam. Those are yours to open.'</p></div>")
b.table(["rcnc, stage S6 (the machine on the network)", "From today"], [
    ["every virtual drive and the controller carry a fixed id, set once", "ch 1"],
    ["the alarm and event log in SQLite: one table, one INSERT per event", "ch 2"],
    [k("GET /axes") + " and the job list as JSON endpoints beside the drive link, one pool shared", "ch 2"],
    ["a trend page for axis positions and layer times", "ch 3"],
    ["drive telemetry as fixed-size binary frames, not text", "ch 4"],
])
b.wisdom("Give every device a name, file every reading, show the trend, and send numbers as numbers.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the day</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["UUID v4", "a random 128-bit id, almost surely unique", "1"],
    ["fast-rng", "a uuid feature: a quicker, bigger random source", "1"],
    ["field init shorthand", "write " + k("collector_id") + " once when the variable has the field's name", "1"],
    [k(".env") + ", dotenvy", "a file of settings loaded into the environment", "2"],
    ["migration", "a numbered SQL file that builds or changes the tables", "2"],
    ["synthetic key", "an id column that only numbers the rows", "2"],
    ["connection pool", "a set of open database connections, shared by cloning", "2"],
    [k("bind"), "fill a $1, $2 slot of a query with a value", "2"],
    ["REST API, endpoint", "a URL that answers with data, here JSON", "2"],
    [k("Extension"), "Axum's way to hand shared state (the pool) to every handler", "2"],
    [k("fetch") + " / " + k("fetch_all"), "rows one by one as a stream / all at once in a Vec", "2"],
    [k("TryStreamExt::try_next"), "await the next row of a stream that can fail", "2"],
    [k("Path") + " extractor", "takes a part of the URL into a handler argument", "2"],
    [k("GROUP BY") + ", " + k("MAX"), "one row per collector, with its newest time", "2"],
    [k("Html"), "an Axum answer that is a web page", "3"],
    ["CDN, integrity hash", "a library loaded from the web, checked by its hash", "3"],
    ["ECharts", "a free JavaScript library that draws graphs", "3"],
    ["bincode", "a serde format that writes values as raw bytes", "4"],
    ["binary protocol", "numbers sent as bytes, not as text", "4"],
    ["little-endian", "the least significant byte first (bincode's default)", "4"],
    ["bandwidth", "how many bytes a link can carry per second", "4"],
])

b.render(HERE / "records_room_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
print("pdf:", OUT)
