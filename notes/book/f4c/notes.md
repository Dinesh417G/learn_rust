# Ultimate Rust Foundations, Module 4 "Memory", lessons 4.10-4.13 + Review: discussion notes (Book 12)

Student's word 2026-12-09 ("Continue to book 12"). Plan: `notes/book/f4_plan.md`. Captured 2026-12-09 from the Ardan
player at 1.75x, audio only (raw transcripts in the gitignored `ardan/capture/2.4.11`-`2.4.14`; the first take of
2.4.11 recorded silence and is kept aside as `2.4.11_silent`). Every point of each video, in my own words. Every output
quoted is a real run on this PC (`code/ws_run.py`, Rust 1.96, edition 2024, crates from the local cache only: bumpalo
3.20.3, slab 0.4.12, bytemuck 1.25.2, cc 1.4.7, libc 0.2). "(note: ...)" marks what I checked on today's Rust that the
video does not say, or says differently.

## 2.4.11 4.10 Memory Fragmentation, Allocators and Arenas (7:38)
- Esoteric, rarely needed, hard to demo: a quick tour through the curriculum text.
- Fragmentation: a program that runs for a long time (servers run for years). Ask for a big block, another big block,
  free the first: a hole. A good allocator puts later requests into the holes (like the old Windows defrag), but over
  time requests may not fit the holes: memory looks used that you are not using. Worse on some platforms.
- Fix one: switch the global allocator to jemalloc. Cargo.toml dependency jemallocator (0.5 when he checked), then a
  `#[global_allocator] static GLOBAL: Jemalloc = Jemalloc;` line at the top ("not the most friendly syntax").
  jemalloc used to be Rust's default allocator; it and Windows do not always get along, so Rust now uses the
  platform allocator. On Linux it sometimes beats the system allocator by a lot; it was FreeBSD's default. Its website
  shows instrumentation to visualise memory use. On LibreQoS (statistics-heavy, Linux queues read about once every
  millisecond, graphed) it gave a substantial improvement. (note: jemallocator is not in this PC's crate cache: not run.)
- Fix two: an arena. What you are stuck with on many embedded platforms; not so useful on a server with plenty of
  memory; very useful when the system must fit something tiny.
- Bump arena: allocate one chunk up front; every later allocation goes inside it; no freeing of single items (so
  allocate what you need up front and know the sizes). Also solves cycles: things inside may point at each other,
  and the whole arena is deleted at once. Crate bumpalo: `Bump::new()`, an allocation limit (8K, ideal for embedded),
  `arena.alloc(...)`; the "collections" feature lets you put Strings and Vecs inside.
  Real run (`ar_bump.out`): `x = 42, name = laser, layers = [1, 2, 3, 4, 5]`, `arena holds 448 bytes`, and 10,000 bytes
  more is refused (`memory allocation failed`). (note: try_alloc_... gives an error instead of a crash.)
- Big downside: Drop is never called for what lives in a bump arena (do not keep file handles there). An unstable
  compiler feature would fix it. Real run (`ar_no_drop.out`): the boxed value prints `Dropping the boxed one`, the one
  in the arena never does.
- Slab arena: used inside quite a few libraries already met. Like a HashMap with a capacity set up front (may complain
  past it, can be set to grow). Insert, insert, insert, remove one in the middle: its slot is marked vacant instead of
  shifting the whole Vec (no remap, no copy); the next insert fills the vacant slot. Real run (`ar_slab.out`): keys 0,
  1, 2; z removed, slot 1 vacant; the recoater gets key 1; x still at key 0. (note: crate slab 0.4 grows past
  `with_capacity(4)`: 5 in use, capacity 8.)
- A whirlwind tour on purpose: Rust scales down to tiny systems, the tools are there when you need them.

## 2.4.12 4.11 Packing, Reordering & Mangling (5:26)
- From his book Rust Brain Teasers: OneByte (u8), TwoBytes (u16), ThreeBytes (u16 + u8), FourBytes (u32); size_of
  prints 1, 2, 4, 4. Three bytes is four. Real run (`pk_sizes.out`): the same, and the packed one 3.
- Alignment: today's 32/64-bit CPUs read data on aligned boundaries much faster, so Rust quietly adds a padding byte.
  Wasted, harmless, unless memory is tight, or you send it over the network expecting exactly three bytes.
- `#[repr(packed)]` removes the padding: 3. For ordinary use, don't: at best slower (the CPU loads four bytes and
  hands you part), at worst things stop compiling the way you expect. Use it to match a C program or a protocol that
  packs. (note, real run `pk_packed_ref.out`: `&t.a` on a packed struct is E0793, "reference to field of packed struct
  is unaligned", a misaligned reference is undefined behaviour.)
- Reordering: with fields a, b, c, d there is no guarantee they sit in memory in that order; the compiler may reorder
  them for speed. When the data comes from C or the network, `#[repr(C)]` keeps your order. (note, real run
  `pk_reorder.out`: u8, u32, u8 in Rust's order is 8 bytes with b first; with repr(C) 12 bytes in the written order.)
- Name mangling: the names stored in the binary are not your names. Usually irrelevant; when another language calls
  you through FFI it must find the name: `#[no_mangle]` keeps it. No speed cost; otherwise let Rust mangle, pack and
  reorder: on the boundaries only. (note, real run `pk_names.out`: in the assembly `say_hello` is
  `_ZN5names9say_hello17hc352ac691b0149a1E`, the no_mangle one stays `say_hello_c`. Edition 2024 writes
  `#[unsafe(no_mangle)]`: plain `#[no_mangle]` is "unsafe attribute used without unsafe", `pk_no_mangle.out`.)

## 2.4.13 4.12 From Bytes to Types (12:03)
- A blob of bytes from the network or a file (the thumbnail server's images) into a Rust type. Serde with bincode
  encodes tightly; sometimes you want the bytes directly: blast your data to disk exactly as it is, no fat format.
- bytemuck: not portable (Intel to ARM, endianness not handled), but very quick. He adds it with the derive feature
  (derives may slow compiling, save a lot of typing). It also covers const generics, SIMD and Wasm.
- `OurData { number: u16, tag: [u8; 8] }` with `Zeroable` (bytemuck can make all-zero values) and `Pod` (plain old
  data: just data, no pointers, a promise). Two records: 1 hello, 2 world. `cast_slice` gives the same memory seen as
  bytes, no copy (bytemuck hides the unsafe; transmute could do it). `fs::write("data.bin", bytes)`; read it back,
  cast back to `&[OurData]`, print. The file is tiny; the ASCII codes are inside. `String::from_utf8` turns a tag back
  into text. (note: bytemuck_derive is not in the cache, so the two impls are written by hand as `unsafe impl`, which
  is what the derive writes after checking there is no padding; with `#[repr(C)]`. Real run `by_bytemuck.out`: 20 bytes,
  `[1, 0, 104, 101, 108, 108, 111, 0, 0, 0, 2, 0, ...]`, read back the same.)
- Protocols care about byte order: big-endian (high byte first), little-endian, native. Rust has it built in; Tokio
  has a framing system worth looking up.
- His own protocol: `OurData { number: u16, tag: String }`, file bytes.bin: write the u16 little-endian and assert 2
  bytes written; a string the way String stores it: its length as u64 little-endian (assert 8), then the characters.
  Read: the whole file into a Vec (read_exact piece by piece for big files); `u16::from_le_bytes(bytes[0..2]
  .try_into().unwrap())` (try_into panics if it cannot; or use ?), the u64 length, then `from_utf8` of the rest. He
  forgot Debug: the compiler gives the right message, explains something else at length, then the right answer again.
  Real run (`by_protocol.out`): 21 bytes `[12, 0, 11, 0, 0, 0, 0, 0, 0, 0, 72, 101, ...]`, read back `OurData { number:
  12, tag: "Hello World" }`. (note: 12 as le `[12, 0]`, be `[0, 12]`, native `[12, 0]` on this PC; the same record as
  JSON is 33 bytes. The missing Debug: `by_no_debug.out`, E0277.)
- Downside: you write the reader and the writer yourself. Upside: no wasted space. When you control both ends of a
  network service: JSON is fat (field names, 123 as three characters); a binary format sends a one-byte record type
  and 123 in one byte. For IoT devices that send data, save the bandwidth. Module 5 does exactly that.

## 2.4.14 4.13 Safely Interacting with Other Languages & Surprise: Memory Leaks are Safe! (17:09)
- FFI, the foreign function interface: call other languages from Rust, and Rust from C, Go, C++, Java. Rust was built
  to play nice on the playground: pick the best tool, mix them. Abstract; come back later if it is over your head.
- "C libraries" may be Fortran or anything else: C is the lingua franca; almost every language can compile to a
  C-compatible library with a header file.
- Calling C: the curriculum's `c_rust` project. A tiny C library, `int double_it(int x)` returns twice x.
  Build dependencies (besides dependencies and dev-dependencies) exist only during the build: the cc crate pulls in a
  C/C++ compiler suite. A `build.rs` next to Cargo.toml is compiled and run before your program: `cc::Build::new()
  .file(...).compile(...)` compiles the C and links it in.
- By hand: an `extern "C"` block with the Rust form of the C header (types and names are the other way round).
  A Rust port in a module, unit tests comparing the two (port C to Rust only for a reason: nobody maintains the C,
  you want to extend it in Rust, you fear what it does). Calling C is always unsafe: not Rust being snarky, Rust
  cannot check another language's soundness. (note, real runs: `ff_both_ways.out` `C says 42, Rust says 42`;
  `ff_test.out` 1 passed. Edition 2024 writes `unsafe extern "C"`: the old form is "extern blocks must be unsafe",
  `ff_extern_plain.out`; a call outside unsafe is E0133, `ff_call_no_unsafe.out`.)
- Over half an i32: Rust in debug panics on overflow, C wraps and gives the wrong answer; checked and overflowing
  operations exist if wrapping is what you want. (note, real run `ff_overflow.out`: C `-2147483648`, checked `None`,
  wrapping `-2147483648`, plain Rust panics 'attempt to multiply with overflow', exit 101. With the number in plain
  sight the compiler refuses to build at all: `ff_overflow_const.out`, `#[deny(arithmetic_overflow)]`.)
- bindgen (needs the LLVM toolchain) reads C headers and writes the Rust declarations; can run inside the build.
  Many crates with `-sys`-style names are wrappers around a library in another language, sometimes with a nicer
  interface on top. (note: not run here.)
- The other way: Rust for C or Go. libc as a dependency; `[lib] crate-type`: the default rlib is for Rust; staticlib
  (a .lib on Windows, .a elsewhere) links in statically, dylib/cdylib like any shared library at run time.
  `#[no_mangle] pub unsafe extern "C" fn hello(name: *const libc::c_char)` with a `# Safety` doc: "use a valid C
  string". C strings are memory up to the first zero (forget it and reading runs on; a zero inside cuts it); Rust,
  Pascal and Go keep the length apart, so CStr / CString convert. `CStr::from_ptr` is the unsafe part (you hope it is a
  real string); `to_str()` and you are in safe Rust. (note, real runs: `ff_staticlib.out`, `rust_c.lib` 12,065,490
  bytes in a debug build; in `ffi_demo` a C function calls the Rust `hello`: `Hello from C`.)
- The header is one line, `void hello(char *name);`. In Go: cgo, the linker flag to rust_c, `#include` the header,
  `C.CString`, call it, timed: a few microseconds per call, getting smaller with every Go version. A Rust speed-up in a
  Go codebase: no shame. cbindgen boilerplate writes headers for you. (note: Go and cbindgen not run here.)
- End of Module 4: CLI apps, serialisation, network sync and async, web, REST, databases, the memory model, Drop:
  "your foundations are in place". Module 5 builds one capstone project that uses all of it.
- The surprise: a memory leak is not unsafe. `std::mem::forget` and `Box::leak` are safe functions; you may want them
  to hand ownership away. He thinks forget should be unsafe; it was decided not, because Rust never promised no leaks.
  With Drop and reference counting you only leak with effort or a cycle. (note, real run `ff_leak.out`: only
  `Dropping the normal one`; the forgotten value and the leaked box never print; the leaked box gives a `&'static mut`.)

## 2.4.15 Module 4 Review (PDF, 14 pages)
- One page per lesson 4.0-4.13: a short summary, key takeaways, key concepts. Nothing new beyond the videos.
- (note: it writes jemalloc as "Gem Allocator", and on 4.12 guesses "ByteMuck (likely intended to be bytes crate)":
  the video uses the bytemuck crate itself, and the bytes crate is a different one.)

## 2.4.16 Module 4 Quiz
- Not opened. The student's to take.
