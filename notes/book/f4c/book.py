"""The Freight Dock: Book 12. Foundations Module 4, lessons 4.10-4.13 (fragmentation, allocators and arenas; packing,
reordering and mangling; from bytes to types; other languages and safe leaks) + the Module 4 Review side page.

Source: the captured videos 2.4.11-2.4.14 and the Review PDF 2.4.15 (every detail in notes.md). Every output box is a
real run: python notes/book/f4c/code/ws_run.py. Build: python notes/book/f4c/book.py
"""
import html
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, car, cross, lines, svg, text, tick, truck  # noqa: E402

b = Book("The Freight Dock - Foundations 4.10-4.13", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "12_foundations_4_freight_dock.pdf"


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
    b.chapter(f"The Freight Dock · Chapter {n}", title, video, story)



# ---- drawings: bays with holes, pallets of crates, the border post ----------------------------------------------
def strip(x, y, cells, w=40, h=40):  # a row of memory cells: label per cell, "" = free, "#" = padding (hatched)
    s = ""
    for i, c in enumerate(cells):
        fill = "url(#hatch)" if c == "#" else "#fff"
        s += f'<rect x="{x + i * w}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="#000" stroke-width="2"/>'
        if c and c != "#":
            s += text(x + i * w + w / 2, y + h / 2 + 5, c, 12, mono=True)
    return s


def mech(x, y, lab="", size=11):  # the mechanic figure of Books 7-11
    s = (f'<circle cx="{x}" cy="{y}" r="9" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<rect x="{x-11}" y="{y+11}" width="22" height="26" rx="5" fill="#fff" stroke="#000" stroke-width="2"/>')
    return s + (text(x, y + 52, lab, size) if lab else "")


HATCH = ('<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
         '<line x1="0" y1="0" x2="0" y2="6" stroke="#000" stroke-width="1.5"/></pattern></defs>')

b.raw("<style>.out { overflow-wrap: anywhere; } .scene { break-inside: avoid; }</style>")

# ============================================================================== COVER
b.cover("The Freight Dock",
        "Rented blocks of bays, the gaps between crates, the weighbridge ticket, and the trucks that cross the border "
        "(Ultimate Rust Foundations, Module 4, lessons 4.10 to 4.13, and the module review)",
        svg(700, 290, HATCH,
            text(170, 30, "a pallet: u16, u8 ... and a gap", 13, weight="bold"),
            strip(70, 45, ["u16", "u16", "u8", "#"], 50, 46),
            truck(400, 40, 0.8, ""), text(470, 30, "freight in, freight out", 13, weight="bold"),
            box(40, 150, 250, 70, ["weighbridge ticket", "[12, 0, 11, 0, 0, 0, ...]"], size=12, bold_first=True),
            f'<line x1="430" y1="140" x2="430" y2="240" stroke="#000" stroke-width="4"/>',
            f'<rect x="430" y="150" width="200" height="10" fill="#000"/>',
            text(530, 185, "the border post: C on the other side", 12, italic=True),
            text(350, 275, "the last of the memory module: the edges of the lot, and the roads out of it", 13,
                 italic=True)),
        "Black and white, for printing. Every box marked real run was printed by the machine.")

b.raw('<div class="chap"><div class="num">Before the gate opens</div><h1>How to read this story</h1>'
      "<p class=\"story\">The road train had left; no circles remained. 'Last day of the memory module,' said the Old "
      "Mechanic. 'The edges. A lot that has been open for years and has holes everywhere, a block of bays you rent up "
      "front, the gaps the loader leaves between crates, the ticket the weighbridge prints, and the border post where "
      "the trucks from other countries come in. And at the very end, a surprise about abandoned vehicles.' This story "
      "is lessons 4.10 to 4.13, the last four of Module 4, and a side page on the module review.</p></div>")
b.table(["In the story", "In Rust", PLC], [
    ["a lot open for years, full of holes no truck fits", "memory fragmentation", "(none: memory fixed at download)"],
    ["a different lot office", "a global allocator, jemalloc", "(none)"],
    ["a block of bays rented up front, cleared all at once", "a bump arena (bumpalo)", "a DB of fixed size, all of it at once"],
    ["numbered bays with a VACANT sign", "a slab (crate slab)", "a table of slots with a free flag"],
    ["the gap the loader leaves so crates line up", "padding, alignment", "the byte the PLC adds to align a WORD"],
    ["the loader stacks crates his own way", "field reordering", "(a PLC keeps the declared order)"],
    ["the customer's loading plan, kept exactly", k("#[repr(C)]") + ", " + k("#[repr(packed)]"), "{attribute 'pack_mode' := '1'}"],
    ["the yard's job code vs the name on the door", "name mangling, " + k("#[unsafe(no_mangle)]"), "(none)"],
    ["the weighbridge ticket: just numbers", "raw bytes, " + k("bytemuck") + ", " + k("to_le_bytes"), "a byte array sent over Modbus"],
    ["which end of the truck unloads first", "endianness", "the byte swap of a Modbus register"],
    ["the border post, papers checked by hand", "FFI, " + k("unsafe extern \"C\""), "calling a C library from CODESYS"],
    ["a vehicle left in the lot, legally", k("std::mem::forget") + ", " + k("Box::leak"), "(none)"],
])

# ============================================================================== CH 1  4.10
chap(1, "The rented block", "video 2.4.11 · 4.10 Memory Fragmentation, Allocators and Arenas (7:38)",
     "Some yards never close. Servers run for years. Arun looked at a lot that had been open since before he was "
     "born: big trucks had come and gone, and now the free bays were everywhere and nowhere. 'Plenty of room,' he "
     "said, 'and still no bay for a bus.'")
b.raw(svg(700, 150, HATCH,
          strip(20, 30, ["A", "A", "A", "B", "B", "", "", "C", "", "D", "D", "", "E", "", "", ""], 40, 40),
          text(20, 22, "letters = taken, blank = free", 12, anchor="start"), text(260, 90, "hole: 2", 12),
          text(360, 90, "1", 12), text(480, 90, "1", 12), text(600, 90, "3", 12),
          box(20, 112, 200, 30, ["a bus needs 4 bays in a row"], size=12, r=3),
          text(470, 135, "7 bays free, no room for the bus: fragmentation", 12, italic=True)))
b.p("A good lot office fits new vehicles into the holes, like the old Windows defrag. Over years it can still lose: "
    "the program seems to use more memory than it does. Two ways out, says the video, for the rare day you need them.")
b.table(["Way out", "What it is", "Here"], [
    ["a different lot office", "jemalloc as the global allocator: one dependency and a " + k("#[global_allocator]") +
     " line. Rust's default once; it and Windows do not always get along, so Rust now uses the platform's. On "
     "LibreQoS (Linux queues read about every millisecond) it gave a big improvement.", "not run: the crate is not on this PC"],
    ["an arena", "ask once for one big block and do everything inside it. Embedded boards live like this.", "run below"],
])
panel("A block of bays, rented up front", "bumpalo: the limit is 8K, as for a small board; with the collections "
      "feature even a String and a Vec live inside.",
      src("arena_demo/src/main.rs", "arena_demo/src/main.rs", (5, 23)), outbox("ar_bump"),
      after="Nothing is freed one by one: the whole block goes when the arena goes. That also ends the circles of "
            "Book 11: inside the block anything may point at anything.")
panel("Nobody checks out of a rented block", "", src("arena_demo/src/bin/no_drop.rs", "arena_demo/src/bin/no_drop.rs", (12, 20)),
      outbox("ar_no_drop"),
      after="The big downside: Drop never runs for what lives in a bump arena. Never park a file handle there.")
panel("Numbered bays with a VACANT sign", "A slab: like a HashMap with numbered slots. Libraries you already used "
      "keep one inside.", src("arena_demo/src/bin/slab.rs", "arena_demo/src/bin/slab.rs", (4, 22)), outbox("ar_slab"),
      after="Removing z did not shift anything: slot 1 just got the sign, and the recoater took it. The last line is "
            "not in the video: this slab grows past the capacity asked for.")
b.mentor("A whirlwind tour on purpose. Know they are there; Rust scales down to the smallest board.")
b.mentor("A PLC is an arena all its life: every data block sized at download, nothing freed one by one. That is "
         "why a PLC never fragments.", PLC)

# ============================================================================== CH 2  4.11
chap(2, "Gaps on the pallet", "video 2.4.12 · 4.11 Packing, Reordering & Mangling (5:26)",
     "Three crates, three bytes, said the delivery note. The pallet came back four bytes long. 'The loader leaves a "
     "gap,' said the Old Mechanic, 'so the next pallet starts on a line the forklift can reach fast.'")
panel("How big is it really?", "From his book Rust Brain Teasers:",
      src("packing_demo/src/main.rs", "packing_demo/src/main.rs", (13, 35)), outbox("pk_sizes"))
b.raw(svg(700, 120, HATCH,
          text(20, 25, "ThreeBytes", 13, anchor="start", weight="bold"), strip(140, 5, ["a", "a", "b", "#"], 50, 34),
          text(370, 27, "4: one padding byte (hatched)", 12, anchor="start"),
          text(20, 85, "packed", 13, anchor="start", weight="bold"), strip(140, 65, ["a", "a", "b"], 50, 34),
          text(370, 87, "3: no gap, slower to reach", 12, anchor="start")))
b.p("Today's CPUs read aligned data much faster, so Rust quietly wastes a byte. Harmless, unless memory is tight, or "
    "the other end of a cable expects exactly three bytes. " + k("#[repr(packed)]") + " removes the gap. For ordinary "
    "use, do not: at best slower, at worst things stop compiling the way you expect:")
panel("A reference into a packed pallet", "Not in the video:", gate_says("pk_packed_ref"))
b.p("The loader may also stack the crates in his own order. Usually you never notice; when the data comes from C or "
    "a cable, it must match theirs. " + k("#[repr(C)]") + " keeps the order you wrote:")
panel("Who decides the order", "Not in the video:", src("packing_demo/src/bin/reorder.rs", "packing_demo/src/bin/reorder.rs", (5, 23)),
      outbox("pk_reorder"),
      after="Rust put the u32 first and saved four bytes. repr(C) kept a, b, c and padded twice.")
b.p("And the names. Inside the compiled file your function names are not your names: the yard writes its own job "
    "codes. Another language calling in must find the name on the door, so it is kept with no_mangle:")
panel("The job code and the name on the door", "Not in the video:",
      src("packing_demo/src/bin/names.rs", "packing_demo/src/bin/names.rs", (2, 15)), outbox("pk_names"),
      gate_says("pk_no_mangle"),
      after="Edition 2024 writes " + k("#[unsafe(no_mangle)]") + ": two functions with one kept name would clash, "
            "and that is your promise to keep.")
b.mentor("Let the compiler pad, reorder and mangle. It knows better than I do. Turn them off on the boundaries only.")
b.mentor("CODESYS has the same switch: {attribute 'pack_mode' := '1'} on a STRUCT that must match a fieldbus frame "
         "byte for byte.", PLC)

# ============================================================================== CH 3  4.12
chap(3, "The weighbridge ticket", "video 2.4.13 · 4.12 From Bytes to Types (12:03)",
     "The weighbridge does not print sentences. It prints numbers, in a fixed order, on a narrow strip. 'Bytes in, a "
     "type out,' said the Old Mechanic. 'And a type in, bytes out, when the ticket goes to head office.'")
b.p("Serde with a binary format (bincode) packs tightly. Sometimes you want even less: the data exactly as it sits in "
    "memory, straight to disk. The crate bytemuck does that, quickly, but not portably: Intel to ARM may differ "
    "(endianness is not handled).")
panel("Plain old data, straight to disk", "The video derives " + k("Zeroable") + " and " + k("Pod") + "; the derive "
      "crate is not on this PC, so here the two impls are written by hand: what the derive writes after checking "
      "there is no padding (chapter 2).",
      src("bytes_demo/src/main.rs", "bytes_demo/src/main.rs", (4, 36)), outbox("by_bytemuck"),
      after=k("cast_slice") + " copies nothing: the same memory, seen as bytes. 104 101 108 108 111 is 'hello' in "
            "ASCII; 32 would be a space. Pod = plain old data: a promise that any bit pattern is a valid value.")
b.p("Or write the ticket's layout yourself, a protocol: the number as two bytes, little-endian; then the text the way "
    "a String keeps it, its length first (8 bytes), then the characters.")
panel("Our own ticket format", "", src("bytes_demo/src/bin/protocol.rs", "bytes_demo/src/bin/protocol.rs", (11, 37)),
      outbox("by_protocol"),
      after="The last two lines are not in the video: the byte orders side by side, and what the same record costs "
            "as JSON. " + k("try_into().unwrap()") + " panics if the slice is the wrong size; " + k("?") + " would "
            "hand the error up.")
panel("He forgot Debug", "The video: the right message, a long detour, then the right answer again.",
      gate_says("by_no_debug"))
b.raw(svg(700, 110,
          box(20, 15, 330, 80, ["JSON", '{"number":12,"tag":"Hello World"}', "33 bytes"], size=12, bold_first=True),
          box(370, 15, 310, 80, ["our ticket", "[12, 0, 11, 0 x7, H e l l o ...]", "21 bytes"], size=12, bold_first=True)))
b.p("The price: you write the reader and the writer. The reward: no wasted space. When you control both ends, a "
    "one-byte record type and 123 in one byte beat thirty or forty bytes of JSON. For devices that report over "
    "thin links, save the bandwidth. Module 5 builds exactly that.")
b.mentor("Big-endian, little-endian, native: decide on paper which end of the truck unloads first, then write it "
         "down in the protocol.")
b.mentor("Modbus registers are big-endian 16-bit words, and every PLC programmer has swapped bytes at least once. "
         "to_be_bytes and from_be_bytes are that swap, named.", PLC)

# ============================================================================== CH 4  4.13
chap(4, "The border post", "video 2.4.14 · 4.13 Safely Interacting with Other Languages & Surprise: Memory Leaks are Safe! (17:09)",
     "Trucks from other countries arrive every day. Their papers are in another language and the yard's inspectors "
     "cannot check what is inside. 'So we let them in,' said the Old Mechanic, 'through the border post, with the "
     "papers checked by hand, and we sign for it.'")
b.p("FFI, the foreign function interface. C is the common road language: almost every language can compile to a "
    "C-style library with a header. The video's c_rust project: a one-line C library, " + k("double_it") + ".")
b.raw(svg(700, 150,
          box(20, 20, 190, 50, ["build.rs", "runs before the build"], size=12, bold_first=True),
          arrow(212, 45, 270, 45, "cc", ly=35),
          box(275, 20, 170, 50, ["crust.c, greet.c", "compiled, linked in"], size=12, bold_first=True),
          arrow(447, 45, 505, 45, ""),
          box(510, 20, 170, 50, ["ffi_demo.exe", "Rust + C in one"], size=12, bold_first=True),
          text(350, 110, "build dependencies exist only while building; cc brings a C compiler driver", 12, italic=True),
          text(350, 132, "(here it found the MSVC compiler the Rust toolchain already needs)", 11, italic=True)))
panel("Both ways across the border", "The C side, in " + k("crust.c") + " and " + k("greet.c") + ":",
      filebox("WRITTEN (ffi_demo/src/crust.c)", "ws/ffi_demo/src/crust.c"),
      filebox("WRITTEN (ffi_demo/src/greet.c)", "ws/ffi_demo/src/greet.c"),
      src("ffi_demo/src/main.rs", "ffi_demo/src/main.rs", (1, 45)), outbox("ff_both_ways"), outbox("ff_test"),
      after="Every call into C is unsafe: not Rust being snarky about C, just that Rust cannot check a language "
            "without its rules. A C string is memory up to the first zero; " + k("CStr::from_ptr") + " trusts the "
            "pointer (the unsafe part), " + k("to_str") + " brings you back into safe Rust. The video calls Rust from "
            "a separate C program; here C and Rust share one program, the same crossing in both directions.")
panel("The border post's new rules (edition 2024)", "Not in the video:", gate_says("ff_extern_plain"),
      gate_says("ff_call_no_unsafe"))
panel("More than half an i32", "", src("ffi_demo/src/bin/overflow.rs", "ffi_demo/src/bin/overflow.rs", (6, 12)),
      outbox("ff_overflow"),
      after="C wraps and gives a wrong answer without a word; Rust in a debug build stops. " + k("checked_mul") +
            " and " + k("wrapping_mul") + " say what you want. " + k("black_box") + " is not in the video: with the "
            "number in plain sight, the gate refuses to build at all:")
panel("", "", gate_says("ff_overflow_const"))
b.p("Writing the declarations by hand is fine for one line. bindgen reads a C header and writes them for you (it "
    "needs the LLVM tools; not run here). Many crates on crates.io are exactly that: a wrapper around a library in "
    "another language, sometimes with a friendlier face.")
panel("Rust for a C or Go program", "The other direction: a library crate built as a static library.",
      filebox("WRITTEN (rust_c/Cargo.toml)", "ws/rust_c/Cargo.toml"), src("rust_c/src/lib.rs", "rust_c/src/lib.rs"),
      outbox("ff_staticlib"),
      after="The header is one line, " + k("void hello(char *name);") + ". A C program links rust_c.lib (.a on "
            "Linux); Go does it through cgo, a few microseconds per call. A Rust speed-up inside a Go codebase: no "
            "shame. cbindgen writes the header for you. (Go and cbindgen not run here.)")
b.p("And the surprise the video ends on: a memory leak is not unsafe. Rust never promised there would be none.")
panel("Abandoned, legally", "No unsafe anywhere in this file:",
      src("ffi_demo/src/bin/leak.rs", "ffi_demo/src/bin/leak.rs", (10, 17)), outbox("ff_leak"),
      after=k("std::mem::forget") + " and " + k("Box::leak") + " are safe functions: sometimes you hand ownership "
            "to someone who will never give it back. He thinks forget should be unsafe; it was decided otherwise. "
            "With Drop and reference counting you only leak with effort, or a circle.")
b.mentor("Rewrite in Rust only for a reason: nobody maintains the C, you want to extend it, or you are afraid of what "
         "it does. Otherwise call it, and test the two against each other.")
b.mentor("A CODESYS library written in C (a SysLib, an external function) is the same border post: the runtime "
         "trusts the papers.", PLC)

# ============================================================================== SIDE PAGE: REVIEW + QUIZ
b.raw('<div class="chap"><div class="num">Side page</div><h1>The review sheet and the quiz</h1>'
      '<p class="story">At the end of the module a clipboard hung by the door: one sheet per lesson, a few lines '
      "each, and a test at the bottom.</p></div>")
b.table(["Item", "What it is", "In this book series"], [
    ["2.4.15 Module 4 Review (PDF, 14 pages)", "one page per lesson 4.0 to 4.13: a summary, takeaways, key words", "Books 10, 11 and 12"],
    ["2.4.16 Module 4 Quiz", "the module's questions", "not opened: yours"],
])
b.p("Two slips on the sheet: it spells jemalloc 'Gem Allocator' (that is how it sounds in the video), and for lesson "
    "4.12 it guesses the crate was really 'bytes'. It was not: the video adds bytemuck, and that is what ran in "
    "chapter 3 here.")

# ============================================================================== ROAD TODAY
b.raw('<div class="chap"><div class="num">Notes from the road</div><h1>Where today\'s road differs from the video</h1></div>')
b.table(["In the video", "Today (Rust 1.96, edition 2024, this PC)", "Ch"], [
    ["jemallocator as the global allocator", "not in this PC's crate cache: not run", "1"],
    ["the slab complains past its capacity", "slab 0.4 grew: 5 in use, capacity 8", "1"],
    ["(not shown)", "over the bump limit: try_alloc gives 'memory allocation failed', no crash", "1"],
    ["#[repr(packed)] may stop things compiling", "a reference to a packed field: E0793", "2"],
    ["(not shown)", "u8, u32, u8: 8 bytes in Rust's order (u32 first), 12 with repr(C)", "2"],
    ["#[no_mangle]", "edition 2024 wants #[unsafe(no_mangle)]", "2, 4"],
    ["bytemuck with features = [\"derive\"]", "bytemuck_derive not cached: unsafe impl Zeroable / Pod by hand", "3"],
    ["extern \"C\" { ... }", "edition 2024 wants unsafe extern \"C\" { ... }", "4"],
    ["the Rust version crashes past half an i32", "with a constant the build fails (deny arithmetic_overflow); hidden, it panics", "4"],
    ["a C program and a Go program call Rust", "C calls Rust inside one program; the staticlib builds (12 MB debug); Go not run", "4"],
])

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">Closing time</div><h1>What the yard knows now</h1>'
      "<p class=\"story\">Three books on one lot. Arun walked it a last time: the workbench, the bays, the crane's "
      "board, the road train gone, the rented block cleared at once, a pallet with its one gap, a ticket of numbers, "
      "and the border post. 'Your foundations are in place,' said the Old Mechanic. 'Next we build one thing that "
      "uses all of it.' That is Module 5.</p></div>")
b.table(["rcnc, stage S7 (bits on the wire)", "From today"], [
    ["the 1 ms cycle allocates nothing: buffers set up at start, an arena if needed", "ch 1"],
    ["CiA 402 controlword 0x6040 and statusword 0x6041 as #[repr(C)] structs that match the frame", "ch 2"],
    ["telemetry frames as our own little-endian ticket, not JSON", "ch 3"],
    ["one extern \"C\" function for the LinuxCNC side, # Safety written, tested against the Rust port", "ch 4"],
])
b.wisdom("Inside the yard, let Rust decide. At the border, decide everything yourself, and write it down.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the day</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["memory fragmentation", "free memory in many small holes that big requests do not fit", "1"],
    ["global allocator, " + k("#[global_allocator]"), "the one allocator the whole program uses", "1"],
    ["jemalloc", "an allocator built for long-running programs", "1"],
    ["arena", "one big block asked for once; allocations happen inside it", "1"],
    ["bump arena, bumpalo", "an arena that only moves forward; freed all at once", "1"],
    ["allocation limit", "the most an arena may grow to", "1"],
    ["slab", "numbered slots; a removed one is vacant and reused", "1"],
    ["alignment", "data placed on addresses the CPU reads fastest", "2"],
    ["padding", "bytes the compiler adds to keep fields aligned", "2"],
    [k("size_of"), "how many bytes a type takes", "2"],
    [k("#[repr(packed)]"), "no padding", "2"],
    [k("#[repr(C)]"), "fields in the written order, laid out like C", "2"],
    ["field reordering", "the compiler choosing the order of fields", "2"],
    [k("offset_of!"), "where a field starts inside a struct", "2"],
    ["name mangling", "the compiler's own names for functions in the binary", "2"],
    [k("#[unsafe(no_mangle)]"), "keep a function's name as written", "2, 4"],
    ["serialisation", "turning data into bytes and back", "3"],
    ["bincode", "a tight binary format for serde", "3"],
    ["bytemuck", "a crate that views plain data as bytes and back", "3"],
    [k("Pod") + ", " + k("Zeroable"), "plain old data / may be all zeros", "3"],
    [k("cast_slice"), "the same memory as a slice of another type, no copy", "3"],
    ["endianness", "the order of bytes in a number: big, little, native", "3"],
    [k("to_le_bytes") + ", " + k("from_le_bytes"), "a number to little-endian bytes and back", "3"],
    ["protocol", "an agreed layout of bytes", "3"],
    ["FFI", "the foreign function interface: calls between languages", "4"],
    [k("unsafe extern \"C\""), "declare functions that live in C", "4"],
    ["build.rs", "a script cargo compiles and runs before the build", "4"],
    ["build dependency", "a crate used only while building, like cc", "4"],
    ["bindgen / cbindgen", "C header to Rust declarations / Rust to a C header", "4"],
    [k("CStr") + ", " + k("CString") + ", " + k("c_char"), "C strings: zero-terminated text", "4"],
    [k("crate-type") + ": staticlib, cdylib", "build a library other languages link", "4"],
    ["overflow", "a result too big for its type: Rust panics in debug, C wraps", "4"],
    [k("checked_mul") + ", " + k("wrapping_mul"), "say what happens on overflow", "4"],
    [k("std::mem::forget") + ", " + k("Box::leak"), "safe ways to leak on purpose", "4"],
])

b.render(HERE / "freight_dock_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
print("pdf:", OUT)
