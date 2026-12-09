"""The Return Road: Book 15. Ultimate Rust Foundations: Next Steps (Part 3), lessons 1.0-1.4 (bi-directional
communication, sending commands, the collector's diet, file reading, adapting files in flight) plus the review.

Source: the captured videos 3.1.1-3.1.5 and the Review PDF 3.1.6 (every detail in notes.md). The code in code/ws is
written from the videos' description. Every output box is a real run: python notes/book/n1/code/ws_run.py.
Build: python notes/book/n1/book.py
"""
import html
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, cross, svg, text, tick, truck  # noqa: E402

b = Book("The Return Road - Foundations Next Steps 1.0-1.4", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "15_foundations_next_steps_return_road.pdf"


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


def gate_says(name, first=None, last=None):
    return outbox(name, "THE GATEKEEPER SAYS (real build)", first, last)


def panel(title, txt="", *blocks, after=""):
    s = f'<div class="scene"><h3>{E(title)}</h3>'
    if txt:
        s += f"<p>{txt}</p>"
    s += "".join(blocks)
    if after:
        s += f"<p>{after}</p>"
    b.raw(s + "</div>")


def chap(n, title, video, story):
    b.chapter(f"The Return Road · Chapter {n}", title, video, story)


def side(title, sub, story):
    b.raw(f'<div class="chap"><div class="num">{E(sub)}</div><h1>{E(title)}</h1><p class="story">{E(story)}</p></div>')


# ---- drawings ---------------------------------------------------------------------------------------------------
def hut(x, y, lab=""):
    s = (f'<path d="M{x},{y + 30} L{x + 35},{y} L{x + 70},{y + 30} Z" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<rect x="{x + 6}" y="{y + 30}" width="58" height="40" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<rect x="{x + 27}" y="{y + 46}" width="16" height="24" fill="#ccc" stroke="#000" stroke-width="1.5"/>')
    return s + (text(x + 35, y + 88, lab, 11) if lab else "")


def office(x, y, w=120, h=80, lab="the office"):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="2.4"/>'
         f'<path d="M{x - 8},{y} L{x + w / 2},{y - 26} L{x + w + 8},{y} Z" fill="#fff" stroke="#000" stroke-width="2.4"/>'
         f'<rect x="{x + w / 2 - 14}" y="{y + h - 34}" width="28" height="34" fill="#ccc" stroke="#000" stroke-width="1.5"/>')
    return s + text(x + w / 2, y + h + 18, lab, 12, weight="bold")


def envelope(x, y, w=40, h=26, lab=""):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<path d="M{x},{y} L{x + w / 2},{y + h * 0.55} L{x + w},{y}" fill="none" stroke="#000" stroke-width="1.5"/>')
    return s + (text(x + w / 2, y + h + 14, lab, 11) if lab else "")


def slip(x, y, lab="ACK", w=46, h=30):
    s = (f'<path d="M{x},{y} L{x + w - 10},{y} L{x + w},{y + 10} L{x + w},{y + h} L{x},{y + h} Z" fill="#fff" '
         f'stroke="#000" stroke-width="2"/><path d="M{x + w - 10},{y} L{x + w - 10},{y + 10} L{x + w},{y + 10}" '
         f'fill="none" stroke="#000" stroke-width="1.5"/>')
    return s + text(x + w / 2, y + h / 2 + 5, lab, 11, weight="bold", mono=True)


def ledger(x, y, w=60, h=80, lab=""):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="2.4"/>'
         f'<rect x="{x}" y="{y}" width="10" height="{h}" fill="#000"/>')
    for i in range(4):
        s += f'<line x1="{x + 18}" y1="{y + 16 + i * 14}" x2="{x + w - 8}" y2="{y + 16 + i * 14}" stroke="#000" stroke-width="1.2"/>'
    return s + (text(x + w / 2, y + h + 16, lab, 11) if lab else "")


def shelf(x, y, w=150, h=90):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="2.4"/>'
    s += f'<line x1="{x}" y1="{y + h / 2}" x2="{x + w}" y2="{y + h / 2}" stroke="#000" stroke-width="2"/>'
    for r in range(2):
        for i in range(9):
            s += (f'<rect x="{x + 8 + i * 15}" y="{y + 6 + r * h / 2}" width="11" height="{h / 2 - 12}" fill="#fff" '
                  f'stroke="#000" stroke-width="1.3"/>')
    return s


def station(x, y, w, h, rows, dark=False):
    return box(x, y, w, h, rows, size=11, bold_first=True, fill="#ddd" if dark else "#fff")


def belt(x1, x2, y):
    s = f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="#000" stroke-width="3"/>'
    for cx in range(int(x1) + 8, int(x2), 30):
        s += f'<circle cx="{cx}" cy="{y + 7}" r="5" fill="#fff" stroke="#000" stroke-width="1.5"/>'
    return s


def hbar(x, y, value, scale, h=16, fill="#fff", lab=""):
    w = value * scale
    s = f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" fill="{fill}" stroke="#000" stroke-width="1.5"/>'
    return s + (text(x + w + 6, y + h - 3, lab, 10, anchor="start", mono=True) if lab else "")


# ---- real numbers from the runs --------------------------------------------------------------------------------
QUEUE = b.out_text("queue")
Q = re.findall(r"readings made by the collector: (\d+)\nreads on the server: (\d+), first: Received (\d+) bytes"
               r"(?:\n'Ack received' lines: (\d+))?\nrows stored in SQLite: (\d+)", QUEUE)
(Q14_MADE, Q14_READS, Q14_FIRST, _, Q14_ROWS), (Q15_MADE, Q15_READS, Q15_FIRST, Q15_ACKS, Q15_ROWS) = Q
ACK_ROWS = re.search(r"rows in timeseries: (\d+)", b.out_text("ack_run")).group(1)
LAD = re.findall(r"^(.+?)\s{2,}([\d,]+) bytes\s+\(without uuid\s+([\d,]+)\)", b.out_text("diet"), re.M)
SIZE = {lab.strip(): int(v.replace(",", "")) for lab, v, _ in LAD}
NOID = {lab.strip(): int(v.replace(",", "")) for lab, _, v in LAD}
SZ = [int(v.replace(",", "")) for _, v, _ in LAD]
NZ = [int(v.replace(",", "")) for _, _, v in LAD]
NIGHT = b.out_text("diet_nightly")
NIGHTLY = int(re.search(r"collector\.exe\s+([\d,]+) bytes", NIGHT).group(1).replace(",", ""))
NIGHT_VER = re.search(r"^rustc (.+)$", NIGHT, re.M).group(1)
TRIES = []
for blk in NIGHT.split("# try: ")[1:]:
    head = blk.splitlines()[0]
    label = head.split("   (")[0]
    note = head.split("   (", 1)[1].rstrip(")") if "   (" in head else ""
    cmd = next(l for l in blk.splitlines() if l.startswith("$ "))
    env = re.search(r"RUSTFLAGS=(.+)\)$", cmd)
    size = re.search(r"collector\.exe\s+([\d,]+) bytes", blk)
    if size:
        res = f"builds: {size.group(1)} bytes"
    elif "real panic strategy" in blk:
        res = "error in core: 'panic_immediate_abort is now a real panic strategy!'"
    elif "__fastfail" in blk:
        res = "link fails: unresolved external symbol core::os::windows::__fastfail"
    else:
        res = next(l for l in blk.splitlines() if "error" in l)[:90]
    TRIES.append((label, note, env.group(1) if env else "", res))
PANIC_IA = NIGHT[NIGHT.index("$ panicker"):].strip()
BLOAT = b.out_text("diet_bloat")
BLOAT_STD = re.search(r"^\s*[\d.]+%\s+([\d.]+)%\s+([\d.]+KiB) std$", BLOAT, re.M)
BLOAT_FILE = re.search(r"the file size is ([\d.]+KiB)", BLOAT).group(1)
READ = b.out_text("read")
MEM = dict((w.strip(), float(m)) for w, m in re.findall(r"^(.+?)\s+10000000 lines in\s+\d+ ms\s+peak private memory\s+([\d.]+) MB",
                                                         b.out_text("read_mem"), re.M))


def big_ms(way):
    return [int(v) for v in re.findall(rf"run \d  {re.escape(way)}\s+10000000 lines in\s+(\d+) ms", READ)]


def rng(way):
    v = big_ms(way)
    return f"{min(v)}-{max(v)}"


BIG_SIZE = re.search(r"big_10M_lines\.txt\s+([\d,]+) bytes", READ).group(1)
SMALL_SIZE = re.search(r"war_and_peace_size\.txt\s+([\d,]+) bytes", READ).group(1)
ADAPT = b.out_text("adapter")
ADAPT_BYTES = re.search(r"body received (\d+) bytes", ADAPT).group(1)

b.raw("<style>.out { overflow-wrap: anywhere; } .scene { break-inside: avoid; } img { display: block; margin: 4px 0 10px; }</style>")

# ============================================================================== COVER
b.cover("The Return Road",
        "The office starts answering, the hut's kit goes on a diet, the archive learns to read a thick ledger, and a "
        "stamping line changes the goods on their way out (Ultimate Rust Foundations: Next Steps, lessons 1.0 to 1.4)",
        svg(700, 330,
            hut(10, 40, "the hut"), truck(95, 58, 0.55, ""), envelope(112, 30, 34, 22),
            arrow(200, 70, 300, 70, "envelope", ly=62), arrow(300, 100, 200, 100, "slip: received", ly=118),
            office(320, 55, 120, 75, "the office"), slip(227, 128, "ACK"),
            text(560, 80, "one slip", 12, italic=True), text(560, 98, "for every envelope", 12, italic=True),
            ledger(20, 190, 50, 70, "the ledger"), belt(90, 560, 250),
            station(120, 200, 100, 40, ["reader", "chunks"]), station(250, 200, 100, 40, ["lines", "one by one"]),
            station(380, 200, 100, 40, ["STAMP", "your code"], dark=True), arrow(560, 230, 620, 230),
            box(625, 205, 65, 50, ["the", "customer"], size=11),
            text(350, 315, "two roads back: answers to the huts, goods to the customer", 13, italic=True)),
        "Black and white, for printing. Every box marked real run was printed by the machine.")

b.raw('<div class="chap"><div class="num">Before the gate opens</div><h1>How to read this story</h1>'
      "<p class=\"story\">The Records Room finished Ultimate Rust Foundations: huts with name plates, vans that "
      "queue, an office that files every envelope and a window that draws the trend. Next Steps is the short course "
      "after it: five videos, a review and a quiz. Two lessons build on the yard (the office answers; the hut's kit "
      "gets lighter), two take the reader somewhere new (the archive's thick ledger; the stamping line). The code is "
      "written from what the videos describe, and every output was printed on this PC.</p></div>")
b.table(["In the story", "In Rust", PLC], [
    ["the return slip", "an ACK: a small reply down the same TCP connection", "the handshake bit, REQ / ACK"],
    ["the two-way road and the one-way chute", "TCP and UDP", "a confirmed and an unconfirmed send"],
    ["orders written on the slip", "commands from the server to the collector", "a setpoint written back to a node"],
    ["the van's diet", "release-profile options and dependency trimming", "fitting a program into a small CPU"],
    ["the thick ledger", "a big file on disk", "a long log file on the SD card"],
    ["page by page from the shelf", "a buffered reader (BufReader)", "reading a file in blocks"],
    ["a window in the wall onto the shelf", "a memory-mapped file (mmap)", "-"],
    ["the stamping line", "a stream adapter (Tokio Stream)", "a scaling block between input and HMI"],
    ["the station bolted to the floor", "pinning, pin-project-lite", "-"],
])

# ============================================================================== CH 1  1.0 + 1.1
chap(1, "The return slip", "videos 3.1.1 · 1.0 Bi-Directional Communication (12:16) and 3.1.2 · 1.1 Sending Commands (0:43)",
     "Every evening the vans pulled in, the clerk filed the envelopes, and the vans drove off without a word. 'How "
     "does a hut know its envelope arrived?' asked Arun. 'It does not,' said the Old Mechanic. 'Yet. The road runs "
     "both ways. From today the office hands every van a slip: received.'")
b.p("The collector and the server already share a TCP connection, and a connection carries words in both "
    "directions. An answer buys two things. First an acknowledgement, an " + k("ACK") + ": the server says it got "
    "the data and stored it; no ACK, and the data is sent again. Later, orders: a collector that also runs the "
    "lights can be told to switch them; a device can be told to sleep, shut down, install an upgrade, or back off "
    "and come back when the server has room.")
b.raw(svg(700, 165,
          text(170, 18, "TCP: a two-way road", 13, weight="bold"),
          hut(10, 40, "hut"), arrow(95, 62, 235, 62, "envelope", ly=54), arrow(235, 92, 95, 92, "slip", ly=110),
          office(250, 45, 80, 60, "office"),
          text(530, 18, "UDP: a one-way chute", 13, weight="bold"),
          hut(370, 40, "hut"), arrow(455, 75, 590, 75, "paper", ly=67),
          office(600, 45, 80, 60, "office"), cross(520, 120), text(520, 150, "the way back is unknown", 11, italic=True)))
b.p("The price: it ties the project to TCP. UDP only goes one way; a reply sent to the address a UDP packet came from "
    "may never arrive, because of NAT and firewalls in between. TCP is the more reliable road, if a little heavier.")
panel("The slip lives in the shared library", "The same rule as before: a type used at both ends, and its encode "
      "and decode, go into " + k("shared_data") + ". One variant for now, " + k("Ack(u32)") + ": the number leaves "
      "room to say which message arrived. No magic number, no CRC: the connection is open and the envelope's seal "
      "already proved itself, so the slip is plain bincode.",
      src("shared_data/src/lib.rs", (36, 49)),
      after="Serialize and Deserialize to write it, Debug to print it while looking for trouble, Clone and Copy to "
            "hand it around, PartialEq to compare it with the ACK you expect.")
panel("The round trip, and the slip on the wire", "One more unit test: encode " + k("Ack(123)") + ", decode it, "
      "compare.", outbox("sd_test"), outbox("show_ack", "NOT IN THE VIDEO: THE SLIP, BYTE BY BYTE (real run)"),
      after="Eight bytes: four for the variant, four for the number, little-endian. The envelope it answers is 56.")
panel("The clerk writes the slip", "In the server's connection loop: the reading was decoded and the INSERT did not "
      "fail, so all is well. Build the ACK, encode it, write it down the socket the task still holds.",
      src("server/src/collector.rs", (45, 52)))
panel("The van waits for its slip", "The collector's " + k("send_queue") + ", quite a bit longer now. Connect; a "
      "buffer for the answers; take the first envelope; send it; read the answer. Nothing read (0 bytes) means the "
      "office has hung up: the envelope goes back on the queue. Not an ACK: back on the queue too. An ACK: say so, "
      "next envelope.", src("collector/src/main.rs", (19, 43)),
      after="Two new things on the collector side: the error " + k("UnableToReceive") + " next to "
            + k("UnableToSend") + ", and " + k("std::io::Read") + ": the TCP stream is now also a reader. The "
            "comparison wants the whole value, " + k("Ack(0)") + ". One corner the video leaves as it is: when "
            + k("read") + " itself fails, the " + k("?") + " returns before the envelope is put back, so that one "
            "is dropped.")
panel("Ack received", "Server first, then the collector, about five seconds.", outbox("ack_run", first=1, last=13),
      after=f"Every 56-byte envelope is answered within a few milliseconds; {ACK_ROWS} readings, {ACK_ROWS} rows in "
            "the table. Bidirectional communication: if something goes wrong in transit, the hut knows.")
b.raw(svg(700, 245,
          text(175, 16, "Book 14: the van dumps the queue", 13, weight="bold"),
          truck(10, 62, 0.5, ""), envelope(20, 44, 22, 15), envelope(46, 44, 22, 15), envelope(72, 44, 22, 15),
          envelope(98, 44, 22, 15), arrow(105, 92, 200, 92, "one read", ly=84),
          office(210, 70, 90, 60, "clerk"), tick(318, 95), text(345, 125, "1 filed", 11),
          envelope(205, 168, 30, 20), cross(220, 208, 12), envelope(243, 168, 30, 20), cross(258, 208, 12),
          envelope(281, 168, 30, 20), cross(296, 208, 12), text(258, 238, "3 never filed", 11, italic=True),
          text(530, 16, "Book 15: one envelope, one slip", 13, weight="bold"),
          truck(370, 62, 0.5, ""), envelope(380, 44, 22, 15),
          arrow(465, 84, 580, 84, "envelope", ly=76), arrow(580, 114, 465, 114, "slip", ly=132),
          office(590, 70, 90, 60, "clerk"), text(530, 185, "the next envelope waits", 11, italic=True),
          text(530, 203, "for the slip: all filed", 11, italic=True)))
panel("Not in the video: the queue, before and after the slip",
      "The bug found in the Courier Run: a collector that queued while the office was closed sent the whole queue "
      "down one connection, the office read it in one go and decoded only the first envelope. Here the collector "
      "starts alone, the office opens 8 seconds later, both are stopped 6 seconds after that; Book 14's programs "
      "against today's.", outbox("queue"),
      after=f"Book 14: {Q14_MADE} readings made, the first read was {Q14_FIRST} bytes (four envelopes at once), "
            f"{Q14_ROWS} rows stored. Book 15: {Q15_MADE} made, {Q15_READS} reads of {Q15_FIRST} bytes, {Q15_ACKS} "
            f"slips, {Q15_ROWS} rows. Waiting for the slip before the next envelope is what makes the queue safe.")
panel("The queued envelopes arrive one by one", "Book 15's run from the start: three refused connections "
      "(each takes about 2 s on Windows), then the office opens and the queue drains, slip by slip.",
      outbox("queue_log", first=1, last=19))
b.p("Real systems number their slips. A message queue such as RabbitMQ acknowledges every message that matters, "
    "by name: I got this one, and this one. Zeros are enough for a proof of concept. The road is also ready for "
    "orders: after its ACK a collector could read 'turn the light on'.")
b.road("Lesson 1.1 · the bonus page", [
    "Video 1.1 is 43 seconds long: with both directions open, sending commands back is possible, and it is shown "
    "in a text document attached to the section. Extra credit, beyond the plan.",
    "That document was not found as a download on the lesson page, and the Review PDF only names it. Nothing from "
    "it is in this book: the orders on the slip stay an idea here."])
b.mentor("A message is not delivered when you send it. It is delivered when the other side says so.")
b.mentor("The handshake you already wire: REQ set, the partner sets ACK when the data is in, then REQ drops. Modbus "
         "does it for you: no response, no write. A send with no acknowledge is a hope.", PLC)

# ============================================================================== CH 2  1.2
chap(2, "The van on a diet", "video 3.1.3 · 1.2 Giving the Collector a Diet (16:39)",
     "A new hut was to go up the mountain, where the only computer is a board the size of a biscuit: a Raspberry Pi "
     "Zero. 'It fits already,' said the Old Mechanic, 'but we go the whole hog. Every gram out, as long as we keep "
     "the standard library. Without it, life gets painful.'")
b.p("The method is the same every time: change one setting, " + k("cargo build --release") + ", look at the size "
    "of " + k("collector.exe") + ". The settings go into a " + k("[profile.release]") + " section of Cargo.toml; in "
    "a workspace it applies to the whole workspace. Here is the last step, every option on:")
panel("The profile at the end of the ladder", "", filebox("WRITTEN (ws/Cargo.toml, the last step)", "diet_profile.out"))
b.table(["Step (each keeps the ones above)", "What it does, in the van", "His bytes", "Here (real run)"], [
    [k('opt-level = "s"'), "fold the load small, without trying too hard", "510,464", f"{SZ[1]:,}"],
    [k('opt-level = "z"'), "fold it harder; sometimes smaller", "507,940", f"{SZ[2]:,}"],
    [k("strip = true"), "peel the labels off the boxes (symbols, debug info)", "506,880", f"{SZ[3]:,}"],
    [k("lto = true"), "pack across the crates: see what nobody uses", "437,248", f"{SZ[4]:,}"],
    [k("codegen-units = 1"), "one packer for the whole van, not one per core", "about 424K", f"{SZ[5]:,}"],
    [k('panic = "abort"'), "leave the first-aid kit behind", "335,872", f"{SZ[6]:,}"],
    ["nightly, std rebuilt for size", "rebuild the van itself lighter", "175,104", f"{NIGHTLY:,}"],
])
mx = 520000
b.raw(svg(700, 250,
          text(10, 16, "bytes of collector.exe: his (white) and here (grey)", 12, anchor="start", weight="bold"),
          *[s for i, (lab, his, ours) in enumerate([
              ("start", None, SZ[0]), ("s", 510464, SZ[1]), ("z", 507940, SZ[2]), ("strip", 506880, SZ[3]),
              ("lto", 437248, SZ[4]), ("cgu 1", 424000, SZ[5]), ("abort", 335872, SZ[6]), ("std", 175104, NIGHTLY)])
            for s in ([text(48, 42 + i * 27, lab, 11, anchor="end")]
                      + ([hbar(55, 30 + i * 27, his, 560 / mx, 10, "#fff", "about 424K" if his == 424000 else f"{his:,}")] if his else [])
                      + ([hbar(55, 40 + i * 27, ours, 560 / mx, 10, "#bbb", f"{ours:,}")] if ours else []))]))
panel("Read it top to bottom", "",
      after=f"Here the start is already {SZ[0]:,} bytes, smaller than his first step: sysinfo has had its default "
            "features (and rayon with them) switched off since the Courier Run. The order is his: s a little, z a "
            "little more, LTO the big one, one codegen unit a few thousand, panic abort another "
            f"{SZ[5] - SZ[6]:,}. One step goes the wrong way: strip makes the file "
            f"{SZ[3] - SZ[2]} bytes bigger. On Windows the debug information already lives in a separate "
            + k(".pdb") + " file, so there is little left in the .exe to peel off. Strip is still worth it on "
            "Linux, and for not telling the world how the program was written.")
b.p("Why each one costs time: LTO lets the optimizer follow calls across crates (it can inline a piece of serde you "
    "call all the time) and see what is never used; he has seen a production build go from 5-10 minutes to an hour "
    "and a half with it, and still found it worth it. Cargo normally compiles in parallel units, one per core, each "
    "blind to the others; one unit finds a few more optimizations, and nothing warns you that they were missed. "
    "Below a certain size, smaller is also faster: the program sits in the CPU's cache.")
panel("Not in the video: what panic = \"abort\" leaves out",
      "A tiny program: a laser that switches off in its " + k("Drop") + ", and a read past the end of an empty Vec.",
      src("panicker/src/main.rs", (2, 15)), outbox("panic"),
      after="He says abort 'is not going to display something friendly, it is just going to crash'. Today the "
            "message is still printed: the panic hook runs before the abort. What is gone is the unwinding: "
            "'Drop: laser off' never appears, and the exit code is 0xC0000409 instead of 101. Only the rebuilt "
            "nightly standard library (below) removes the message too: there the program just stops. For a machine: never let Drop be the only "
            "thing that switches a laser off.")
panel("The extreme step: rebuild the standard library", "On Rust nightly, where features still being tested live "
      "(they may change), with the Rust source added: " + k("rustup toolchain install nightly") + ", "
      + k("rustup component add rust-src --toolchain nightly") + ", then one long command from the curriculum: "
      + k("cargo +nightly build") + " with " + k("-Z build-std") + " (build our own standard library), panic "
      "immediate abort for the library too, and " + k("--target") + " for the machine (" + k("rustc -vV") + " "
      "tells it: x86_64-pc-windows-msvc). The binary then lands in " + k("target/<platform>/release") + "; the "
      "old one in target/release still has the old size. His result: 175,104 bytes, from 510K, without changing a "
      "line of code.")
b.p(f"Here: {k('rustup toolchain install nightly --profile minimal --component rust-src')}, which gave "
    f"{k(NIGHT_VER)}. Then his command, and then six more tries, each a real build of the same collector "
    "with the full profile from the ladder:")
b.table(["Try", "What changed", "What happened"], [
    [str(i + 1), (note if note.startswith(label + ":") else label + (f"; {note}" if note else ""))
     + (f" ({k('RUSTFLAGS=' + env)})" if env else ""), res]
    for i, (label, note, env, res) in enumerate(TRIES)])
panel("Two surprises on the road today", "",
      after="First: the video's switch is gone. Immediate abort is now a panic strategy of its own, and core itself "
            "refuses to build with the old flag; the error names the new spelling. Second: on this nightly, a "
            "standard library rebuilt at opt-level s or z does not link on Windows: one tiny function of core, "
            + k("__fastfail") + " (the instruction that kills a process on the spot), goes missing. A plain hello "
            "world shows the same: it links at opt-level 3 and fails at z. Turning LTO off did not help. What "
            "worked: one more section, " + k("[profile.release.package.core]") + " with " + k("opt-level = 3")
            + ". Cargo even warns that this line 'did not match any packages', and yet without it the link fails. "
            "Nightly is the testing channel: this is what testing looks like.")
panel("The van rebuilt", "The last try, and the panicker program from above built the same way:",
      f'<div class="lbl">THIS PC (real run)</div><div class="out">'
      f'{E(chr(10).join(l for l in NIGHT.splitlines() if l.startswith("target/")))}{chr(10)}{chr(10)}{E(PANIC_IA)}</div>',
      after=f"{NIGHTLY:,} bytes, from {SZ[6]:,} with every stable option on: about "
            f"{round(100 * (SZ[6] - NIGHTLY) / SZ[6])}% less, without changing a line of code. His was 175,104. "
            "The panicker now prints 'laser on' and nothing else: no message, no Drop, exit 0xC0000409. "
            "Small, and silent when it fails.")
panel("What is still in the van?", "His tool: " + k("cargo install cargo-bloat") + ", then " + k("cargo bloat")
      + ": where did all my bytes go? 4% was rand_chacha, which he never asked for, and rayon, which he never "
      "used. " + k("cargo tree") + " tells who brought them: uuid (random v4 ids pull in a random-number "
      "generator, 'pretty darn big') and sysinfo (rayon is one of its default features). bincode is lean; syn is "
      "everywhere, because procedural macros need it.", outbox("diet_bloat", "THIS PC (real run)", 1, 16),
      outbox("diet_tree"),
      after=f"cargo bloat builds its own copy with the names kept ({BLOAT_FILE}). The biggest share of the code "
            f"is the standard library itself, {BLOAT_STD.group(1)}% ({BLOAT_STD.group(2)}): that is the part the "
            "rebuilt van above trims. Among the single functions, after main and collect_data, come float formatting "
            "and the backtrace printer. Today the same culprit has a new name: uuid 1.26 brings rand 0.10, which brings chacha20; "
            "rand_chacha is gone, and rayon is not in the tree at all. His idea, a hut that asks the office for "
            "its name on first contact instead of rolling dice, was tried here as " + k("collector_noid") + " (the "
            f"same collector without the uuid crate): {NZ[6]:,} bytes against "
            f"{SZ[6]:,}, about {(SZ[6] - NZ[6]) // 1000}K "
            "less, not the 50K he guessed.")
b.mentor("First the free steps: profile options. Then weigh the load and ask of every crate why it is in the van.")
b.mentor("Like fitting a program into a small CPU: switch the compiler to 'optimize for size', take out the unused "
         "library blocks, and drop the diagnostics you will never read on site. Keep what makes the plant safe.", PLC)

# ============================================================================== CH 3  1.3
chap(3, "The thick ledger", "video 3.1.4 · 1.3 Optimizing File Reading (6:56)",
     "In the archive stood a ledger as thick as War and Peace. 'There is a man called BurntSushi,' said the Old "
     "Mechanic, 'who wrote ripgrep. It searches files like grep, only so fast that Microsoft and some Linux "
     "distributions ship it instead. Let us see how a Rust program reads a thick book quickly.'")
b.raw(svg(700, 190,
          text(115, 16, "carry the whole ledger", 12, weight="bold"), ledger(20, 40, 60, 80), arrow(85, 80, 135, 80),
          box(140, 50, 75, 60, ["desk", "all of it"], size=11), text(115, 150, "read_to_string", 11, mono=True),
          text(350, 16, "a page at a time", 12, weight="bold"), shelf(255, 35, 120, 90), arrow(380, 80, 420, 80),
          box(425, 55, 55, 50, ["one", "page"], size=11), text(350, 150, "BufReader", 11, mono=True),
          text(595, 16, "a window onto the shelf", 12, weight="bold"), shelf(520, 35, 150, 90),
          f'<rect x="545" y="25" width="95" height="110" fill="none" stroke="#000" stroke-width="3" stroke-dasharray="8,5"/>',
          text(595, 150, "mmap", 11, mono=True), text(595, 170, "the OS brings the pages as you look", 10, italic=True)))
panel("Three readers, from his video", "The naive one reads the whole file into one String and splits it into "
      "lines: never on a server (a few thousand copies of War and Peace and the memory is gone). The buffered one "
      "from Foundations reads a chunk at a time. The third maps the file: " + k("cargo add memmap2") + " (memmap "
      "with bug fixes; why a new crate and not a new version, he does not know).",
      src("reader/src/lib.rs", (5, 25)),
      after="The " + k("unsafe") + " is there because the call goes almost straight to the operating system (mmap on "
            "Unix, a longer name on Windows): the file handle is mapped onto an area of virtual memory and treated "
            "as one big slice of bytes; the kernel pages it in and out. A big array of bytes is what the "
            "bytes-to-types tricks of Foundations want: zero copy, slices laid over structs.")
panel("His numbers", "", after="War and Peace, about 66,000 lines: naive 17 ms in debug; buffered 51 ms debug, "
      "9 ms release; mmap 11 ms, about the same, because the file is small and opening it is the slowest part. Then "
      "a 1 GB file of 10 million random lines, release: read_to_string 2,311 ms (two seconds: somebody notices, and "
      "the whole gigabyte sits in RAM), buffered 853 ms, mmap 701 ms, the winner, while still splitting into lines "
      "inefficiently. A pattern search over the mapped bytes, split into threads, came close to 300 ms in his tests.")
panel("The same race on this PC", "No download of War and Peace: a small program writes made-up words instead, "
      "one file the size of the novel and one of 10 million lines. Two ways are added that are not in the video: "
      "counting the newline bytes of the mapped file on one core, and on every core with rayon.",
      outbox("read", first=1, last=15), src("reader/src/lib.rs", (34, 40)))
panel("The big file, three runs", "", outbox("read", first=16),
      after=f"His order does not hold here. read_to_string {rng('read_to_string')} ms is faster than BufReader "
            f"{rng('BufReader')} ms: the file had just been written, so it sat in Windows' file cache, and this PC "
            "has the RAM. mmap with a BufReader on top is no faster than the plain BufReader, because the time goes "
            "into making a new String for every one of the 10 million lines; read_to_string's " + k("str.lines()")
            + " only borrows slices. Counting bytes on one core takes "
            f"{rng('mmap, count bytes')} ms; on all 12 cores with rayon {rng('mmap + rayon')} ms, his 'close to 300'.")
panel("What decides it on a server: memory", "One process per way, the peak of its private memory measured.",
      outbox("read_mem"),
      after=f"read_to_string holds the whole gigabyte: {MEM['read_to_string']:,.0f} MB. The buffered reader "
            f"needs {MEM['BufReader']} MB; the mapped ways {MEM['mmap + BufReader']}-{MEM['mmap + rayon']} MB, "
            "because the mapped pages belong to the file cache, not to the program. A thousand users at once: the "
            "first way needs a terabyte, the others almost nothing.")
b.mentor("Do not carry the ledger to your desk. Read it from the shelf, and if you must look everywhere at once, "
         "cut a window and send twelve clerks.")
b.mentor("A data log on the controller's SD card: you read it in blocks, you never load a year of records into "
         "the work memory. Same rule.", PLC)

# ============================================================================== CH 4  1.4
chap(4, "The stamping line", "video 3.1.5 · 1.4 Adapting Files In Flight (14:09)",
     "A customer asked the archive for a file, but in capital letters. 'We do not copy it, change it and send the "
     "copy,' said the Old Mechanic. 'We build a line: the file goes onto a belt, a station stamps each line as it "
     "passes, and the belt only moves when the customer takes the next piece.'")
b.p("Foundations already streamed a file to a customer through Axum: async reading is marginally slower, because "
    "it yields to be a good citizen, but it is self-pacing: each step awaits the slowest part of the chain, which "
    "should be the network. Here the file changes on the way. Tokio calls the tool a stream adapter: a stream goes "
    "in, a stream comes out. The template is his, from production; tokio-util has a few more examples.")
b.raw(svg(700, 150,
          ledger(5, 30, 45, 60, "file"), belt(60, 610, 110),
          station(60, 40, 105, 55, ["BufReader", "bytes, KB chunks"]),
          station(190, 40, 105, 55, ["LinesStream", "one String"]),
          station(320, 40, 105, 55, ["ToUpper", "your code"], dark=True),
          station(450, 40, 105, 55, ["Axum body", "chunked"]),
          arrow(560, 68, 610, 68), box(612, 40, 80, 55, ["browser", "(slow)"], size=11),
          text(350, 140, "every station waits for the one after it: nothing piles up", 11, italic=True)))
panel("The parts list", "tokio (the runtime), axum (the web server), tokio-stream (ready-made streams and "
      "adapters: a file or an iterator into a stream), tokio-util (a few more IO tools), and pin-project-lite.",
      src("adapter/Cargo.toml"))
panel("The handler: the belt is built", "main is the usual one: a Router, the root bound to " + k("handler")
      + ", listen, serve. The handler returns " + k("impl IntoResponse") + " to build exactly the answer wanted.",
      src("adapter/src/main.rs", (20, 35)),
      after="No file: a 404, not a crash. Tokio's own BufReader, because reading an async file one character at a "
            "time is very slow ('ask the C world about getchar'). LinesStream, from tokio-stream, hands out one "
            "line per await; under it could be a file, the network or a piece of hardware. Axum 0.8 has no "
            + k("StreamBody") + " any more (found in the Front Office): " + k("Body::from_stream") + ". The headers "
            "say: a TOML file, as an attachment. The input is the project's own Cargo.toml: 'we've read War and "
            "Peace enough times'.")
panel("The stamp: an adapter bolted to the floor", "The messy part. A stream is polled through a pinned pointer: "
      "the value must not move while the runtime relies on it. Writing the pinning by hand gets gnarly, so nearly "
      "every project uses pin-project-lite: wrap the struct in " + k("pin_project!") + " and mark the inner stream "
      + k("#[pin]") + ".", src("adapter/src/main.rs", (37, 61)),
      after="Like an iterator, " + k("Stream") + " names what one poll hands out. " + k("poll_next") + " always "
            "takes the pinned self and the context (the link to the running runtime) and returns a " + k("Poll")
            + ": here is a line, not ready yet (ask later), or the end. rust-analyzer's 'implement missing members' "
            "writes that frame. The macro's " + k("project()") + " does the pinning work; then poll the inner "
            "stream and change the line as it flies by: capitals plus a line feed. Change the input and the output "
            "and it is any adapter you like.")
panel("Not in the video: without the bolts", "The same adapter with a plain struct and no macro.",
      gate_says("corner_pin"), gate_says("corner_pin2", last=11),
      after="The Gatekeeper's advice, typed in, only leads to the next stop: a pinned " + k("ToUpper")
            + " cannot give its field away. " + k("project()") + " is the way through, and that is why everyone "
            "uses the crate.")
panel("The customer's view", "The server started in its own folder, the page asked for over HTTP; then the same "
      "server started in an empty folder.", outbox("adapter"), outbox("adapter_404"),
      after=f"The browser saves it as Cargo.toml, as in his video; opened, it is the file in capitals, "
            f"{ADAPT_BYTES} bytes in and {ADAPT_BYTES} out. " + k("transfer-encoding: chunked") + " and no "
            "content-length: the server does not know the size in advance; it sends as the belt moves. With no "
            "file, the 404 branch answers.")
b.raw(svg(700, 112,
          station(10, 30, 95, 50, ["file", "fast"]), station(150, 30, 120, 50, ["chain", "BufReader...ToUpper"]),
          box(560, 30, 120, 50, ["client", "slow link"], size=11),
          arrow(105, 45, 150, 45, "read", ly=38), arrow(270, 45, 560, 45, "chunk", ly=38),
          arrow(560, 70, 270, 70, "TCP ACK: ready for more", ly=90, dash=True),
          text(350, 108, "one chunk out, one ACK back, then the next read", 11, italic=True)))
b.p("His drawing, retold: the link to the client is almost always the slow part (unless it is localhost). Each "
    "time the client is ready, one read happens, the chunk runs down the chain and goes out; when the client's TCP "
    "ACK comes back, the chain waits for the next chunk. A server can run thousands of these with hardly any load. "
    "If one must go as fast as possible, give it to a worker thread. With Tokio's framing the same pattern handles "
    "video: projects stream security-camera JPEGs and add a watermark on the way to the customer.")
b.mentor("Change things on the way, not in a copy. Let the slowest station set the pace.")
b.mentor("A scaling block between the input card and the HMI: raw counts in, engineering units out, every scan, "
         "nothing stored in between.", PLC)

# ============================================================================== SIDE PAGE
side("The Next Steps review and its quiz", "Side page · items 3.1.6 and 3.1.7",
     "A 5-page PDF closes the course: one page per lesson, each with key concepts and key takeaways. It holds "
     "nothing the four chapters above do not. Its numbering skips 1.2, so the pages for the videos 1.2, 1.3 and 1.4 "
     "say Lesson 1.3, 1.4 and 1.5; it writes Tokio 'Tokyo' and rand_chacha 'round cha-cha-cha', as the speech was "
     "heard. The quiz after it was not opened: it is yours.")
b.table(["Video", "Review page says", "One line", "Ch"], [
    ["1.0 Bi-Directional Communication", "Lesson 1.0", "ACK, TCP over UDP, binary protocol", "1"],
    ["1.1 Sending Commands", "Lesson 1.1", "orders back to the collector: bonus text document", "1"],
    ["1.2 Giving the Collector a Diet", "Lesson 1.3", "opt-level s/z, LTO, panic abort, cargo bloat, std rebuilt", "2"],
    ["1.3 Optimizing File Reading", "Lesson 1.4", "BufReader, mmap, why ripgrep is fast", "3"],
    ["1.4 Adapting Files In Flight", "Lesson 1.5", "stream adapters, pinning, pin-project-lite", "4"],
])

# ============================================================================== ROAD TODAY
b.raw('<div class="chap"><div class="num">Notes from the road</div><h1>Where today\'s road differs from the video</h1></div>')
b.table(["In the video", "Today (Rust 1.96, edition 2024, this PC)", "Ch"], [
    ["Ack received, Ack received", f"an ACK is 8 bytes; a queue of four arrives as four envelopes and four slips ({Q15_ROWS} of {Q15_MADE} stored, Book 14: {Q14_ROWS})", "1"],
    ["the commands text document", "not found as a download on the lesson page", "1"],
    ["starts at 510,464 bytes (s)", f"{SZ[0]:,} at opt-level 3, {SZ[1]:,} at s: rayon was already off", "2"],
    ["strip: 507,940 to 506,880", f"{SZ[2]:,} to {SZ[3]:,}: 512 bytes bigger (debug info is in the .pdb)", "2"],
    ["panic abort: no friendly message", "the message still prints; Drop does not run; exit code 0xC0000409", "2"],
    ["rand_chacha from uuid, rayon from sysinfo", "chacha20 via rand 0.10; no rayon; without uuid about 9K less", "2"],
    ["nightly build-std: 175,104", f"{NIGHTLY:,}; the old flag is an error now, std at s/z fails to link "
     "(core kept at opt-level 3 works)", "2"],
    ["cargo bloat: rand_chacha 4%", f"std {BLOAT_STD.group(1)}% of the code; chacha20 under 1%", "2"],
    ["War and Peace", f"made-up text of the same size ({SMALL_SIZE} bytes) and a {BIG_SIZE}-byte file", "3"],
    ["1 GB: 2,311 / 853 / 701 ms", f"{rng('read_to_string')} / {rng('BufReader')} / {rng('mmap + BufReader')} ms (file in the cache); rayon {rng('mmap + rayon')} ms", "3"],
    [k("StreamBody"), k("Body::from_stream") + " in axum 0.8; tokio-stream needs its io-util feature", "4"],
    ["pinning by hand 'gets gnarly'", "E0599, then the compiler's own advice gives E0507", "4"],
])

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">End of the road</div><h1>What the yard knows now</h1>'
      "<p class=\"story\">The mountain hut went up with a lighter kit; every envelope came back with its slip; the "
      "archive read the thick ledger without carrying it; and the stamping line hummed at the customer's pace. 'That "
      "is the end of Next Steps,' said the Old Mechanic, and he handed Arun a sealed paper. 'The quiz. That one is "
      "yours to open.'</p></div>")
b.table(["rcnc, stage S7 (bits on the wire)", "From today"], [
    ["the server answers every telemetry frame; the same road later carries 'pause build' back", "ch 1"],
    ["the controller's release profile for a small board: z, LTO, one codegen unit; never rely on Drop to stop the laser", "ch 2"],
    ["a big layer or log file read from the shelf (BufReader) or mapped (mmap), never loaded whole", "ch 3"],
    ["the event log streamed to the HMI page, changed on the way (units, highlights) by an adapter", "ch 4"],
])
b.wisdom("Wait for the slip, pack light, read from the shelf, and let the slowest station set the pace.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the day</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["bidirectional", "both ends of a connection talk and listen", "1"],
    ["ACK, acknowledgement", "a reply that says: got it", "1"],
    ["UDP, NAT, firewall", "one-way packets; address translation and filters that block replies", "1"],
    ["message queue (RabbitMQ)", "a broker that acknowledges every message by name", "1"],
    [k("std::io::Read"), "the trait that lets you read bytes from a stream or file", "1"],
    ["release profile", k("[profile.release]") + " in Cargo.toml: how release builds are made", "2"],
    [k("opt-level") + " s / z", "optimize for size / harder for size", "2"],
    [k("strip"), "remove symbols and debug info from the binary", "2"],
    ["LTO", "link-time optimization: optimize across crate boundaries", "2"],
    ["codegen units", "pieces of a crate compiled in parallel", "2"],
    [k('panic = "abort"'), "stop at once on a panic: no unwinding, no Drop", "2"],
    ["nightly, build-std", "the testing channel of Rust; rebuilding the standard library", "2"],
    ["cargo bloat, cargo tree", "where the bytes are; who brought each crate", "2"],
    ["ripgrep", "a very fast grep written in Rust", "3"],
    [k("BufReader"), "reads in chunks behind the scenes", "3"],
    ["mmap, memmap2", "a file mapped into memory; the crate that does it", "3"],
    ["virtual memory, page", "the OS's view of memory, moved in blocks", "3"],
    ["zero copy", "use the bytes where they are, never copy them", "3"],
    ["stream adapter", "a stream in, a changed stream out", "4"],
    [k("LinesStream"), "tokio-stream's adapter: one line per poll", "4"],
    [k("Stream") + ", " + k("poll_next") + ", " + k("Poll"), "the async iterator, its method, its answer", "4"],
    ["pinning, " + k("Pin"), "a promise that a value will not move", "4"],
    ["pin-project-lite, " + k("project()"), "the macro that does the pinning for a struct's fields", "4"],
    ["chunked transfer", "HTTP sending a body in pieces, size not known in advance", "4"],
])

b.render(HERE / "return_road_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
print("pdf:", OUT)
