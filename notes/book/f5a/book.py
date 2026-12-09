"""The Courier Run: Book 13. Foundations Module 5, lessons 5.0-5.4 (planning the project, shared data structures,
collection daemon Mk 1, collection server Mk 1, error handling in the collector).

Source: the captured videos 2.5.1-2.5.5 (every detail in notes.md). The code in code/ws is written from the videos'
description. Every output box is a real run: python notes/book/f5a/code/ws_run.py. Build: python notes/book/f5a/book.py
"""
import html
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, car, cross, lines, svg, text, tick, truck  # noqa: E402

b = Book("The Courier Run - Foundations 5.0-5.4", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "13_foundations_5_courier_run.pdf"


def k(s):
    return f"<code>{E(s)}</code>"


def filebox(label, rel, keep=None):
    rows = (HERE / "code" / rel).read_text(encoding="utf-8").rstrip("\n").splitlines()
    if keep:
        rows = rows[keep[0] - 1:keep[1]]
    return f'<div class="lbl">{E(label)}</div><div class="code">{E(chr(10).join(rows))}</div>'


def src(label, rel, keep=None):
    return filebox(f"WRITTEN ({label})", "ws/" + rel, keep)


def outbox(name, label="THE MACHINE SAYS (real run)"):
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(b.out_text(name))}</div>'


def netbox(name, first=None, last=None):
    """A network run with the long SubmitData lines shortened to their start: marked in the label."""
    rows = b.out_text(name).splitlines()
    rows = [re.sub(r"(SubmitData \{ collector_id: 0), total_memory: .*\}\)", r"\1, ... })", r) for r in rows]
    if first or last:
        rows = rows[(first or 1) - 1:last]
    return (f'<div class="lbl">{E("THE MACHINE SAYS (real run; each reading shortened to ...)")}</div>'
            f'<div class="out">{E(chr(10).join(rows))}</div>')


def gate_says(name):
    return outbox(name, "THE GATEKEEPER SAYS (real build)")


def panel(title, txt="", *blocks, after=""):
    s = f'<div class="scene"><h3>{E(title)}</h3>'
    if txt:
        s += f"<p>{txt}</p>"
    s += "".join(blocks)
    if after:
        s += f"<p>{after}</p>"
    b.raw(s + "</div>")


def chap(n, title, video, story):
    b.chapter(f"The Courier Run · Chapter {n}", title, video, story)


# ---- drawings: outstations, envelopes, the dispatch office -----------------------------------------------------
def hut(x, y, lab=""):  # an outstation: a small hut with a pitched roof
    s = (f'<path d="M{x},{y + 30} L{x + 35},{y} L{x + 70},{y + 30} Z" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<rect x="{x + 6}" y="{y + 30}" width="58" height="40" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<rect x="{x + 27}" y="{y + 46}" width="16" height="24" fill="#ccc" stroke="#000" stroke-width="1.5"/>')
    return s + (text(x + 35, y + 88, lab, 11) if lab else "")


def office(x, y, w=150, h=110, lab="dispatch office"):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="2.4"/>'
         f'<rect x="{x}" y="{y - 14}" width="{w}" height="14" fill="#000"/>')
    for i in range(3):
        s += f'<rect x="{x + 14 + i * (w - 28) / 3}" y="{y + 16}" width="{(w - 28) / 3 - 10}" height="22" fill="#ccc" stroke="#000" stroke-width="1.3"/>'
    s += f'<rect x="{x + w / 2 - 14}" y="{y + h - 40}" width="28" height="40" fill="#fff" stroke="#000" stroke-width="1.5"/>'
    return s + text(x + w / 2, y + h + 18, lab, 12, weight="bold")


def envelope(x, y, w=46, h=30, lab=""):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<path d="M{x},{y} L{x + w / 2},{y + h * 0.55} L{x + w},{y}" fill="none" stroke="#000" stroke-width="1.5"/>')
    return s + (text(x + w / 2, y + h + 14, lab, 11) if lab else "")


def frame(x, y, cells, h=46):  # (label, bytes, width) per field of one message
    s, cx, at = "", x, 0
    for lab, nb, w in cells:
        s += f'<rect x="{cx}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="2"/>'
        s += text(cx + w / 2, y + 20, lab, 12, weight="bold") + text(cx + w / 2, y + 37, nb, 11)
        s += text(cx + 3, y - 5, str(at), 10, anchor="start", mono=True)
        cx += w
        at = at + int(nb.split()[0]) if isinstance(at, int) and nb.split()[0].isdigit() else "12+n"
    return s


b.raw("<style>.out { overflow-wrap: anywhere; } .scene { break-inside: avoid; }</style>")

# ============================================================================== COVER
b.cover("The Courier Run",
        "Outstations that read their meters every second, sealed envelopes, a courier van, and the dispatch office "
        "that opens them (Ultimate Rust Foundations, Module 5, lessons 5.0 to 5.4)",
        svg(700, 300,
            hut(20, 40, "outstation 1"), hut(20, 170, "outstation 2"),
            truck(150, 60, 0.7, ""), envelope(175, 30), truck(150, 190, 0.7, ""), envelope(175, 160),
            arrow(290, 95, 450, 130), arrow(290, 225, 450, 175),
            office(470, 90, 180, 120),
            text(350, 280, "every second a reading, sealed, carried, opened, checked", 13, italic=True)),
        "Black and white, for printing. Every box marked real run was printed by the machine.")

b.raw('<div class="chap"><div class="num">Before the vans leave</div><h1>How to read this story</h1>'
      "<p class=\"story\">The memory module was over. 'Four modules of tools,' said the Old Mechanic. 'Now one job "
      "that uses them all.' He pinned a plan to the wall: huts out in the field that read their meters, a courier "
      "van, an office that takes the envelopes in. This story is lessons 5.0 to 5.4, the first half of the "
      "capstone. The code here is written from what the videos describe, and every output was printed on this PC.</p></div>")
b.table(["In the story", "In Rust", PLC], [
    ["an outstation that reads its meters", "the collector daemon (sysinfo, a thread)", "a remote I/O station"],
    ["the dispatch office", "the server: tokio, one task per connection", "the SCADA server"],
    ["the envelope and its fixed fields", "the protocol: magic, version, time, size, payload, CRC", "a fieldbus telegram"],
    ["the stamp on the front", "the magic number 1234", "the protocol id in a Modbus TCP header"],
    ["the wax seal", "a CRC32 checksum of the payload", "the CRC16 at the end of a Modbus RTU frame"],
    ["the in-tray between the reader and the van", "an mpsc channel", "a FIFO between two tasks"],
    ["one van trip", "one TCP connection", "one TCP session"],
    ["the out-tray while the office is shut", "a VecDeque queue", "store and forward in a data logger"],
    ["every van at the gate at opening time", "the thundering herd", "every RTU reconnecting after a SCADA restart"],
])

# ============================================================================== CH 1  5.0
chap(1, "The plan on the wall", "video 2.5.1 · 5.0 Introduction & Planning Our Project (6:27)",
     "Arun counted on his fingers: a command line app, threads and channels, async servers and a database, memory "
     "and traits. 'And now?' The Old Mechanic tapped the plan. 'Now we build one thing that is small, fast and "
     "useful, and you keep it as a template for work.'")
b.p("Every project starts with a plan, says the video, even though no plan survives first contact with reality "
    "(Moltke). Agile lets the plan grow as you build; waterfall builds everything and finds the trouble at the end. "
    "Plan anyway. This is version 1, with the meetings skipped because it is a class.")
b.raw(svg(700, 215,
          hut(10, 5, "collector"), hut(10, 112, "collector"),
          arrow(85, 50, 175, 92), arrow(85, 150, 175, 110),
          box(180, 75, 120, 50, ["ingestor", "(server)"], size=12, bold_first=True),
          arrow(300, 100, 360, 100),
          box(365, 75, 110, 50, ["database", "SQLite"], size=12, bold_first=True),
          arrow(475, 100, 530, 100),
          box(535, 75, 150, 50, ["web service", "Axum, JSON, graphs"], size=12, bold_first=True),
          text(390, 175, "lessons 5.0-5.4 build the left half: collectors and ingestor", 12, italic=True)))
b.table(["Part", "What it does", "Here"], [
    ["collector daemon", "runs on each small widget, reads the sensors, sends", "chapter 3"],
    ["ingestor server", "receives from many collectors, stores", "chapter 4"],
    ["web service", "queries the store, shows reports (Apache ECharts on a page)", "next book"],
])
b.p("WidgetCorp sells small low-power widgets that read sensors: the Internet of Things. Nobody ships a sensor with "
    "the class, so the reading is something every computer has and that changes: CPU and memory use. The store is "
    "SQLite so it fits on your computer; in real life a time-series database such as InfluxDB (version 3 is written "
    "in Rust). Nothing new is needed: Axum and SQLite were in Module 3.")
b.mentor("A plan you change is still better than no plan. Write version 1 and let the field correct it.")
b.mentor("The same three layers as a plant: remote I/O in the field, a SCADA server that logs, an HMI that shows "
         "trends.", PLC)

# ============================================================================== CH 2  5.1
chap(2, "The envelope", "video 2.5.2 · 5.1 Shared Data Structures (15:30)",
     "'Before anyone drives,' said the Old Mechanic, 'the huts and the office agree on the envelope. The same form, "
     "the same fields in the same places. Write it once, in one library, and both sides use it.' 'And the meeting "
     "about the form?' asked Arun. 'Skipped. In a real company it takes weeks.'")
b.raw(svg(700, 130,
          frame(10, 30, [("magic", "2 bytes", 85), ("version", "2 bytes", 85), ("time", "4 bytes", 95),
                         ("size n", "4 bytes", 95), ("payload (JSON)", "n bytes", 240), ("CRC32", "4 bytes", 80)]),
          text(10, 105, "byte offsets on top; numbers big-endian (network order); the payload starts at byte 12",
               12, anchor="start", italic=True)))
b.table(["Field", "Why it is there"], [
    ["magic number, first", "the first two bytes tell you at once whether the other side speaks your protocol; if "
     "not, drop the conversation"],
    ["version", "room to grow: 65,535 versions (if ever too few, the last one can mean 'sub-versions follow')"],
    ["timestamp", "Unix seconds since 1970 in a u32: the protocol breaks in 2106, and that is fine"],
    ["payload size", "the receiver knows exactly how many bytes to read; JSON varies in length"],
    ["CRC32 of the payload", "widgets may sit on ropey lines far away: same checksum both ends = what arrived is what "
     "was sent"],
])
b.p("No security: nothing is signed, so whoever learns the form can send a false one. How much that matters is "
    "your company's call. The crate is a library with three dependencies: serde with derive, serde_json, crc32fast.")
panel("The constants and the payload", "The magic number is 1234, 'the same combination as my luggage'. The "
      "collector id is a u128 because a UUID is 128 bits: random ones are printed on everything and are almost "
      "surely unique. The port is mine.",
      src("shared_data/src/lib.rs", "shared_data/src/lib.rs", (14, 32)))
panel("Filling in the envelope", "Versioned in the name, so an encode_v2 can stand beside it later. He measured "
      "about 140 bytes a message, so the Vec is made that big up front and never regrows.",
      src("shared_data/src/lib.rs", "shared_data/src/lib.rs", (34, 49)),
      after=k("to_be_bytes") + " = big-endian, the network's order (Book 12 sent little-endian on its own ticket). "
            + k("extend_from_slice") + " appends each field in the plan's order.")
panel("Opening it at the office", "The exact inverse. Three asserts: wrong stamp, wrong version or a broken seal "
      "stops the program. Inside a thread or a task you may want a Result instead; kept simple for now.",
      src("shared_data/src/lib.rs", "shared_data/src/lib.rs", (51, 65)))
panel("The round trip", "Encode and decode live together, so one test proves they match. The optimiser drops what "
      "a program never calls: the collector will not carry the decoder.",
      src("shared_data/src/lib.rs", "shared_data/src/lib.rs", (71, 83)), outbox("sd_test"))
panel("One envelope, byte by byte", "Not in the video: the test's message laid open, then one bit flipped on the "
      "way, as on a bad line.", src("shared_data/src/bin/show_frame.rs", "shared_data/src/bin/show_frame.rs", (11, 27)),
      outbox("sd_frame"),
      after="[4, 210] is 4 x 256 + 210 = 1234, the stamp. One flipped bit turned collector into comlector, and the "
            "seal caught it: the checksum computed over what arrived is not the one written on the envelope.")
b.mentor("Define the protocol in one library that both sides import. Then the two can never disagree on a field.")
b.mentor("A Modbus RTU frame ends with a CRC16 for the same reason: a noisy RS-485 line flips bits, and the slave "
         "throws away a frame whose CRC does not match.", PLC)

# ============================================================================== CH 3  5.2
chap(3, "The outstation", "video 2.5.3 · 5.2 Collection Daemon Mk 1 (13:22)",
     "The hut was small: a meter reader, an in-tray, and a van. 'Think of a Raspberry Pi Zero,' said the Old "
     "Mechanic. 'Not a tiny chip, but no room to waste. One reader writes a card every second; the driver takes "
     "each card out of the tray and drives it to the office.'")
b.p("The collector depends on shared_data by path and on sysinfo with the feature apple-app-store: it keeps sysinfo "
    "away from calls Apple counts as private, so Mac users get no security error. sysinfo works on differences: "
    "read once, wait a second, then every reading is fresh.")
panel("The meter reader", "Mostly from sysinfo's own instructions. The loop keeps a one-second cadence: it sleeps "
      "only what is left of the second. If a round ever takes longer ('can never happen' happens), it just goes "
      "round again and the ticks slip.",
      src("collector/src/lib.rs", "collector/src/lib.rs", (6, 43)),
      after="collector_id is 0 for now: filled in properly in the next book. On a send error it only prints; later "
            "maybe tracing, or on a tiny box a way to report home.")
panel("The van, Mk 1", "std's TcpStream is tokio's without the async: nothing to await here. Connect, write every "
      "byte, drop the stream: fire and forget. The reader and the driver are split because the road is slower "
      "than the reader; the channel holds the backlog.",
      src("collector/src/bin/mk1.rs", "collector/src/bin/mk1.rs", (7, 26)))
b.raw(svg(700, 110,
          hut(10, 10, "reader thread"), arrow(85, 45, 170, 45, "tx.send", ly=37),
          box(175, 20, 120, 50, ["in-tray", "mpsc channel"], size=12, bold_first=True),
          arrow(295, 45, 380, 45, "rx.recv", ly=37), truck(385, 20, 0.6, ""), arrow(495, 45, 560, 45),
          office(570, 25, 110, 60, "server")))
panel("No office yet", "The video runs it before any server exists:", outbox("cl_mk1_alone"),
      after="About 130 bytes, as he saw. The connection is refused and the unwrap crashes the collector. Fixed in "
            "chapter 5.")
panel("How big is the hut?", "Release build, no size settings at all:", outbox("size"),
      after="His collector was 514,048 bytes (it varies with the Rust version). Here mk1 is 323,584: sysinfo 0.37 with "
            "only its system part turned on. Either way it fits a Pi Zero; the last book of the course shrinks it.")
b.mentor("Small things first: one thread reads, one sends, a channel between them. 73 lines in the video.")
b.mentor("Like a remote I/O station: it scans its inputs on a fixed cycle and reports; the cycle does not wait for "
         "the network.", PLC)

FULL = next(l for l in b.out_text("net_mk1").splitlines() if "Received data" in l).split("| Received data: ", 1)[1]
FM = re.search(r"total_memory: (\d+), used_memory: (\d+), average_cpu_usage: ([\d.]+)", FULL)

# ============================================================================== CH 4  5.3
chap(4, "The dispatch office", "video 2.5.4 · 5.3 Collection Server Mk 1 (9:00)",
     "The office was the opposite of the hut. 'Thousands of huts will call here,' said the Old Mechanic. 'So the "
     "office is built to grow: one clerk per caller, as many as needed, and later a second office behind the same "
     "name.' Arun knew the clerk already: it was Module 3's tokio task.")
b.p("A workspace project called server (in real life a less generic name): shared_data by path, tokio with every "
    "feature (size does not matter here), anyhow. main first returns " + k("Ok(())") + ", so a save lets cargo "
    "check the dependencies before anything else. The service goes in its own module, because a web service will "
    "join it in the same binary.")
panel("Main: start the service and wait", "", src("server/src/main.rs", "server/src/main.rs", (1, 9)),
      after="Spawned, not called, because other services will run beside it; awaiting the handle keeps main alive. "
            "The first ? is the task's join error, the second the service's own.")
panel("The clerk at the door", "The pattern of Module 3: bind, accept forever, one task per caller.",
      src("server/src/collector.rs", "server/src/collector.rs", (7, 28)),
      after="A 1 K buffer for a 130-byte message: a little waste, allocated once and reused. 0 bytes read means the "
            "van has left.")
panel("Office and hut together", "Server first, then the collector Mk 1, stopped after 4 seconds:", netbox("net_mk1"),
      after="One full reading: " + k(FULL) + ": the timestamp, " + f"{int(FM.group(1)):,} bytes of memory (a 32 GB "
            f"PC), about {int(FM.group(2)) / 1e9:.1f} GB used, {float(FM.group(3)):.1f} % CPU. A new connection every "
            "second, opened and closed.")
b.p("Stop the collector before the server, or it crashes. In a resource monitor the server uses almost no CPU; he "
    "saw about 10 MB of memory on Windows. Here, release build (" + k("size.out") + " above): server 6,060 K, the "
    "collector 15,508 K, because " + k("System::new_all()") + " also loads the whole process list.")
b.mentor("Rust is very productive once past the first hill: under an hour of video and the data already flows.")
b.mentor("A SCADA server with a listener per RTU: each connection handled on its own, none blocking another.", PLC)

# ============================================================================== CH 5  5.4
chap(5, "When the office is shut", "video 2.5.5 · 5.4 Error Handling in the Collector (22:46)",
     "Power cuts, reboots, upgrades: some mornings the office door stays shut. The Mk 1 driver found it locked and "
     "simply fell over. 'Never assume the server is there,' said the Old Mechanic. 'That is a recipe for disaster.'")
panel("A proper error slip", "Our own error type with thiserror (very thin: it hardly grows the collector). A bare ? "
      "will not do, because the TcpStream's error is another type:", gate_says("cr_bare_q"),
      after="So " + k(".map_err(|_| CollectorError::UnableToConnect)?") + ": the _ throws the inner details away to "
            "stay small, and the second step gets its own slip, UnableToSend.")
panel("Mk 2: report the trouble, carry on", "", src("collector/src/bin/mk2.rs", "collector/src/bin/mk2.rs", (7, 30)))
panel("Mk 2 on a morning the office opens late", "The collector starts first; the server comes up at 6 seconds:",
      netbox("net_mk2", 1, 14),
      after="Not in the video: 8 readings were encoded, 6 arrived; the trips at 1.18 s and 3.19 s are lost. On Windows "
            "a refused connect to localhost takes about 2 s to fail, so readings wait in the in-tray meanwhile, and "
            "the trip still trying when the office opens gets in.")
b.p("Dropping readings is poor; keeping them forever is poor too. So an out-tray: a " + k("VecDeque") + ", a queue "
    "backed by a vector, with room for 120: about two minutes for the office to reopen before readings are dropped. "
    "Nothing here is critical; losing some is acceptable.")
panel("The driver who keeps the envelope", "The first try took the command by value, then wanted it back for the "
      "out-tray:", src("corners/src/bin/moved.rs", "corners/src/bin/moved.rs", (5, 18)), gate_says("cr_moved"),
      after="The video's fix is the compiler's own note: send_command borrows. The queue owns the reading; popped, it "
            "is ours for a moment, and it must stay ours in case it goes back. No Rc, no clone. "
            + k("encode_v1") + " changed to take a reference for the same reason.")
panel("Mk 3: the out-tray", "Last step of the video's queue: encode once when the reading arrives and keep the bytes, "
      "so a retry does not encode again. send_command gets simpler: it takes " + k("&[u8]") + ".",
      src("collector/src/bin/mk3.rs", "collector/src/bin/mk3.rs", (17, 42)))
panel("Mk 3 on the same late morning", "", netbox("net_mk3", 1, 18),
      after="Two failed trips, two envelopes waiting; at 6.19 s every one of them arrives in a burst, each on its own "
            "connection, then the one-second cadence again. Nothing lost.")
b.raw(svg(700, 160,
          office(540, 30, 140, 90, "the office opens"),
          "".join(truck(20 + (i % 4) * 120, 10 + (i // 4) * 70, 0.55, "") for i in range(8)),
          arrow(500, 75, 535, 75),
          text(260, 155, "thousands of collectors, each emptying its queue at once: the thundering herd", 12,
               italic=True)))
b.p("The thundering herd: open the gate and all the cattle run at once. With thousands of collectors each sending "
    "a ten-reading queue, the office may take ten times its normal load. Plan capacity for it, or add rate "
    "limiting. One part of it is easy to fix: a van per envelope.")
panel("Mk 4: the whole out-tray in one trip", "One connection, every envelope written down it, disconnect only "
      "when the tray is empty:", src("collector/src/bin/mk4.rs", "collector/src/bin/mk4.rs", (16, 41)))
panel("Mk 4 on the same late morning", "", netbox("net_mk4", 1, 16),
      after="Not in the video, and the surprise of the day: three envelopes went down one connection, the office "
            "read 396 bytes in one go, and decoded one. The Mk 1 server treats one read as one message: decode_v1 "
            "takes the first envelope and the other two vanish with no error. A TCP stream has no envelope edges; "
            "the size field in the header is there to cut it.")
b.raw(svg(700, 120,
          envelope(30, 30, 60, 40, "read 1: 132"), envelope(130, 30, 60, 40), envelope(190, 30, 60, 40),
          envelope(250, 30, 60, 40), text(220, 100, "read 2: 396 bytes", 11),
          arrow(330, 50, 420, 50, "decode_v1", ly=42),
          envelope(430, 30, 60, 40), tick(510, 50), cross(560, 50), cross(600, 50),
          text(560, 100, "one opened, two lost", 12, italic=True)))
b.p("In the video the run looks fine ('you're still getting data coming in'): the burst is small and lost readings "
    "print nothing. What is left at the end of the first half: a collector that queues, retries and reuses one "
    "connection; a fast TCP server; still JSON at about 130 bytes a reading. Storing it comes next.")
b.mentor("Errors are values: give each its own name, decide in main what to do with it. Here, try again in a second.")
b.mentor("A data logger that cannot reach SCADA keeps its records and forwards them when the link is back: store "
         "and forward. Modbus TCP carries a length field in every header for the same reason as ours: one TCP read "
         "can hold half a telegram, or three.", PLC)

# ============================================================================== ROAD TODAY
b.raw('<div class="chap"><div class="num">Notes from the road</div><h1>Where today\'s road differs from the video</h1></div>')
b.table(["In the video", "Today (Rust 1.96, edition 2024, this PC)", "Ch"], [
    ["sysinfo with the apple-app-store feature", "sysinfo 0.37.2, default features off, features system + "
     "apple-app-store; calls refresh_cpu_all, cpus, cpu_usage", "3"],
    ["collector.exe 514,048 bytes in release", "mk1.exe 323,584 bytes; mk2 with thiserror 324,096", "3, 5"],
    ["server about 10 MB, collector hardly any", "server 6,060 K, collector 15,508 K (new_all loads every process)", "4"],
    ["(not shown)", "a refused connect on Windows takes about 2 s; Mk 2 lost 2 of 8 readings", "5"],
    ["a bare ? needs map_err", "E0277: `?` couldn't convert the error to `CollectorError`", "5"],
    ["the borrow checker ties us in knots", "E0382, and the compiler itself suggests borrowing the parameter", "5"],
    ["Mk 4: still getting data", "396 bytes in one read, one reading decoded: the Mk 1 server reads one frame per read", "5"],
    ["his port", "this book uses 127.0.0.1:9004", "2"],
])

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">End of the first run</div><h1>What the yard knows now</h1>'
      "<p class=\"story\">Evening. The huts were still reading, the van still running, the office still opening "
      "envelopes, all of it on one PC. 'Half the plan,' said the Old Mechanic. 'Tomorrow: every hut gets its own "
      "name, the office keeps what it opens, and a window shows it.' That is the next book.</p></div>")
b.table(["rcnc, stage S6 (the machine on the network)", "From today"], [
    ["controller and virtual drives share one protocol crate, like shared_data", "ch 2"],
    ["every frame: magic, version, size, CRC; a bad CRC drops the frame, not the controller", "ch 2"],
    ["telemetry: one reader thread, one sender, a channel between", "ch 3"],
    ["the HMI link down: telemetry waits in a bounded queue, store and forward", "ch 5"],
    ["the receiver cuts the stream by the size field, never one read = one frame", "ch 5"],
])
b.wisdom("Seal every envelope, name every error, and never believe one read is one message.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the day</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["capstone", "the project that uses everything from before", "1"],
    ["Internet of Things (IoT)", "small devices that read sensors and report over the network", "1"],
    ["collector, daemon", "a program that runs in the background on each device", "1, 3"],
    ["ingestor", "the server that takes the data in and stores it", "1"],
    ["time-series database", "a database built for readings over time (InfluxDB)", "1"],
    ["protocol", "an agreed layout of bytes between two programs", "2"],
    ["magic number", "fixed first bytes that say 'this is our protocol'", "2"],
    ["version number", "which edition of the protocol a message uses", "2"],
    ["Unix timestamp", "seconds since 1 January 1970", "2"],
    ["payload", "the data a message carries", "2"],
    ["CRC32, checksum", "a number computed from the data; changed data, changed number", "2"],
    ["big-endian, network order", "the most significant byte first", "2"],
    [k("to_be_bytes") + ", " + k("from_be_bytes"), "a number to big-endian bytes and back", "2"],
    [k("extend_from_slice"), "append a slice to a Vec", "2"],
    [k("Vec::with_capacity"), "a Vec with room reserved, so it does not regrow", "2"],
    ["round trip test", "encode, decode, compare", "2"],
    ["UUID, " + k("u128"), "a 128-bit id, random ones almost surely unique", "2"],
    ["sysinfo", "a crate that reads CPU, memory and more", "3"],
    ["feature flag", "a switch in Cargo.toml that turns parts of a crate on", "3"],
    ["cadence", "doing something at a fixed rate, here once a second", "3"],
    ["fire and forget", "send and do not wait for an answer", "3"],
    [k("std::net::TcpStream"), "the blocking TCP connection; tokio's is the async twin", "3"],
    [k("TcpListener") + ", " + k("accept"), "wait for callers; one connection each", "4"],
    [k("handle.await??"), "first the task's join error, then its own", "4"],
    [k("thiserror") + ", " + k("#[error]"), "a crate to write error enums with messages", "5"],
    [k("map_err"), "turn one error type into another", "5"],
    [k("VecDeque"), "a queue backed by a vector: push_back, pop_front, push_front", "5"],
    ["thundering herd", "everyone arrives at once when the gate opens", "5"],
    ["rate limiting", "letting only so many in per second", "5"],
    ["framing", "cutting a byte stream back into messages", "5"],
])

b.render(HERE / "courier_run_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
print("pdf:", OUT)
