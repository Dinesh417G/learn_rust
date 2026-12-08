# Rust learning progress

The teacher updates this file. `[x]` = watched + layer done, `[~]` = started.
Chapter numbers = Ardan "Ultimate Rust Bundle" player. Every chapter with title and length:
`notes/CHAPTERS.md`. Plan, rules and calendar: `notes/ROADMAP.md`. Old minidb tracker and
log: `notes/archive/PROGRESS-minidb.md`.

**Target (changed 2026-11-15):** `rcnc/`, a small machine controller in Rust for a laser
metal printer (3 axes, layer loop, drives, HMI), built stage by stage with the videos.
**Now:** S1 · Parts (skill §14, student's rule 2026-11-29): 10-min separate projects in `parts/`, combined into `rcnc` at the boss. P01 z_plate done (prints `z at -200`, layer 2). P02 laser done (prints `refused 500`, layer 3), twist open. Part list: ROADMAP "Parts". `rcnc` itself rests till the combine step (ends `layer 4 z at -0.16`)
**Hook:** 2026-12-08 22:45 Book 8 DONE and sent: `books/8_foundations_3_real_work.pdf` (35 pages, 7 chapters, Real Work in the Yard: errors = job slips, file I/O = the thick manual, network = the phone line, channels = radios between the bays, shared state = the tool board, select = first horn wins, pinning = chocks on the wheels). Module 3 lessons 3.6-3.12 (items 2.3.7-2.3.13) captured clean (one TTS-leak patch in 2.3.8), notes `notes/book/f3b/notes.md`, real runs `notes/book/f3b/code` (ws_run.py; reqwest 0.13 offline without system-proxy, a live open-meteo call). Road-today finds: serde's ? in an io::Error fn now compiles (serde_json From impl), ParseIntError still E0277; the two-channel select loop sometimes panics at the end ('all branches are disabled', fixed with else); select! starts branches in random order; E0733 now advises Box::pin (works without the async-recursion crate, which is not cached: asked); the &mut future error now reads 'is not a future'. No ticks (capture playback is not the student's watch). Next on the student's go: Book 9 = 2.3.14-2.3.19 (tracing, databases, Axum, thumbnail server, review, quiz). Pending Done-tick 1.5.4-1.5.10 still waits. Earlier: 2026-12-08 21:35 Book 7 DONE and sent: `books/7_foundations_3_service_yard.pdf` (24 pages, 6 chapters, The Service Yard: one mechanic, job cards = futures, foreman = runtime, back shed = spawn_blocking). Module 3 lessons 3.0-3.5 (items 2.3.1-2.3.6) captured clean (two TTS leaks from another session patched), notes `notes/book/f3a/notes.md`, real runs `notes/book/f3a/code` (ws_run.py, tokio 1.54 + futures 0.3.34 offline). Road-today finds: async main body runs on the thread `main`, spawned jobs on `tokio-rt-worker`; an un-awaited spawned ticker is cut off when main ends (spawn_slow: ticks 3-9 never print); two tickers without yield come in chunks on 12 cores, in blocks on one thread; `workers_threads` typo error lists the valid names. No ticks (capture playback is not the student's watch). Next on the student's go: Book 8 = 2.3.7-2.3.13 (errors 42 min, file I/O, network I/O, channels, shared state, select, pinning; ~73 min capture). Pending Done-tick 1.5.4-1.5.10 still waits. 2026-12-08 19:55 back early (hold free). Student: "Start asysc list out the plan first": plan `notes/book/f3_plan.md` (Module 3 in 3 books: 7 = 2.3.1-2.3.6, 8 = 2.3.7-2.3.13, 9 = 2.3.14-2.3.19). Book 7 capture starts on the student's go. 2026-12-08 17:23 HOLD 1/3 till 22:00 ("i will come by 10"). Open: board + P02 `refused 500` / `laser at 200 W` (beam keeps burning). Pocket: "The laser refused 500 W but kept 200 W on: what should the power be after a refusal?" (answer 0, Off = 0 W). On return: `score.py back --chat`; then Book 7 Module 3 async on the student's go; Done-tick 1.5.4-1.5.10 still pending. 2026-12-07 22:05 BYE. All story-book PDFs now in `books/` (latest only, numbered 1-6 in course order; every book.py renders straight into it, a new book takes the next number). Next on the student's go: Module 3 (async, items 2.3.x), same pipeline (capture, notes.md, real runs, book). Pending tick on "Done": 1.5.4-1.5.10. 2026-12-07 21:55 Module 2 lessons 2.0-2.15 (items 2.2.1-2.2.16) captured (16 videos, clean) and told as The Day Shift: `notes/book/f2a/day_shift_story.pdf` (46 pages, 16 chapters, prequel of The Night Shift), notes `notes/book/f2a/notes.md`, real runs `notes/book/f2a/code` (single files via run.py, crates once_cell + dashmap via ws_run.py). Road-today finds: `chunks(8)` = 625 threads; edition 2024 refuses the footgun's `static mut` print (2021 debug loses ~1,000 ticks, release hides it); the RwLock reader holds its lock through its 3 s nap (write waits 2 s; fixed bin shown); try_lock on a local compiles on 2024, E0597 on 2021; DashMap len() waited 7-13 s under 100 busy threads; the 2.15 job worker hangs until tx is dropped. Whole Foundations Module 2 now in two books. No ticks (capture playback marks are not the student's). 22:05 crates core_affinity + thread-priority downloaded at the student's word: Night Shift rebuilt with real affinity (12/12 cores pinned) and priority runs (Low/Medium/High within 0.3 %), 22 pages. Next module on the student's word (Module 3 async = 2.3.x). Earlier: 2026-12-07 19:45 BYE. Next on the student's go: capture Module 2 lessons 2.0-2.15 (2.2.1-2.2.16) and build their story; ask again about the two crates. 2026-12-07 19:30 Coach RETIRED at the student's word (18:20). Foundations 2.16-2.20 (items 2.2.17-2.2.21, thread pool, affinity, priority, Rayon, Rayon pools) captured and told as a separate story: `notes/book/f2/night_shift_story.pdf` (21 pages), notes `notes/book/f2/notes.md`, real workspace `notes/book/f2/code/ws`. Affinity + priority programs wait for permission to download the crates core_affinity and thread-priority (then add them to ws members, run `code/ws_run.py`, rebuild). The 17:20 order "2.1.16 to 2.1.20" meant these lessons, not Module 1's review. 2026-12-07 18:00 Foundations module 1 story book DONE and sent: `notes/book/f1/foundations1_story.pdf` (57 pages, 15 chapters, the CLI app told as the Rustpur gate: register users.json, gate guard = login, parts store = authentication lib, control desk = login_manager; real cargo workspace `notes/book/f1/code/ws`, real runs via `code/ws_run.py`; road-changed page: cargo adds workspace members itself, sha2 0.11 breaks `{:X}`). Waiting for the student's next order. 2026-12-07 17:20 student: "tell this whole concept as a story ... keep every detail you have recorded in memory ... that separate thing and the story is separate ... 2.1.16 to 2.1.20 not covered cover it parallely that a separate story": building (1) `notes/book/f1/notes.md` = every detail of videos 2.1.1-2.1.14 (done; 2.1.15 notes after the retake), (2) the Foundations Module 1 story book `notes/book/f1/book.py` (CLI app retold as the Rustpur gate register), (3) a separate review story from `notes/book/f1/review_notes.md` (Review PDF 2.1.16 + Quiz 2.1.17; module 1 ends at 2.1.17). 2.1.15 first take was MIXED (student played 1.4/1.8 + coach) -> retake recording 17:05. WARNING: the capture playback made Ardan mark Foundations module 1 videos Completed (16/17): they are NOT the student's watching; never `score.py sync --apply` them, tick only on the student's word. 2026-12-07 14:30 "I want all the module 2, 3,4 leave out the exercises": 13 concept videos of Modules 2-4 captured, book `notes/book/m234/modules234_story.pdf` (47 pages, vehicles + PLC panel notes) sent. Still no questions; the 12:45 Done-tick below still waits. 2026-12-07 12:45 "Just complete this module and tell me then will say Done": 1.5.4 captured whole and clean (speakers), picture + code now follow his match with `0..=5` / `6 | 7` and `is_even(*self)`. Module 5 pictures all from videos. Ardan sidebar: 1.5.1-1.5.8 Completed, 1.5.9 Review PDF and 1.5.10 Quiz not marked. On the student's "Done": `score.py tick 1.5.4 1.5.5 1.5.6 1.5.7 1.5.8 1.5.9 1.5.10 --chat` (student's rule: tick whether or not the exercises were done). Then the student has "something in mind". 2026-12-07 12:25 "Watch vedio understand their perspective on the topic and do pictures after that": 1.5.1 Structs + 1.5.2 Exercise H captured (2 takes each), pictures redone from the videos: `structs_video_map.png` (class->struct, verbose init, builder, `::`/`.`, methods, no inheritance) + new `exercise_h_video_map.png` (Polygon as Truck, 5 steps, E0004 without `_`). Rule now: video first, never a picture from the PDF alone. Still NO QUESTIONS till the student says. 2026-12-07 12:20 "try the review pdf based on it make a picture like this for every chapter in this module": Review PDF read; structs picture (5.1 + 5.2) + Module 5 overview picture made; every Module 5 chapter now has a picture. Still no questions. 2026-12-07 11:40 NO QUESTIONS till the student says ("Do ask me questions right now ... i will tell when I can take the question, right now continue to vedio understand it save it, and explain me"). Teacher captured + retold 1.5.6, 1.5.7, 1.5.8 (index `notes/lessons/README.md`); pictures sent, explained. Ticks wait for their "done". 2026-12-07 11:25 "Okay do the next one": 1.5.3 ticked (138/7); 1.5.4 picture sent. Open Gap: fortune's `___` (answer `item.color()`). Bool CLICK left unanswered (1st ask). On "done": tick 1.5.4, send 1.5.5 picture. 2026-12-07 11:20 student reading the traits picture (and replaying 1.5.3 in their own tab); teacher readied 1.5.4 (paint shop, challenge `fortune<T: Paint>` is theirs) and 1.5.5 (depot collections) as lessons + pictures, not sent yet: send each after the student's "done" on the one before. 2026-12-07 11:05 video 1.5.3 retold as vehicles at the student's request ("reframe it in way that i can learn like the car example"): `notes/lessons/1.5.3_traits.md`, picture `notes/img/traits_video_map.png`. Tiles 1, 2, 7 known; 3-6, 8 new, taught one per message. Open Your move (tile 3): "Fit your Horn rule to `bool` so `horn_test(true)` says CLICK." On the student's "done": `score.py tick 1.5.3 --chat`. 2026-12-07 10:42 "if i didn't use what will happen if i use it": three_bays.rs real run (works, 1 bay per vehicle) vs one generic bay; picture `notes/img/trait_with_without.png`. Open Gap (2nd ask of Bus, never a 3rd): Bus `get_sound` body `___`, PAAP. 2026-12-07 10:38 "show me": picture opened on screen; teacher wired Bike (one impl line, bay unchanged), run prints `bay hears: ring ring`. Open Your move: "A Bus joins the depot: wire its horn, sound PAAP." 2026-12-07 10:35 "image please": `notes/img/traits_diagram.png` sent (vehicle + 4-20 mA side by side). 2026-12-07 10:33 "why trait rule is required": 4-20 mA card picture + real E0599 (bay `<T>` with no gate cannot call get_sound). Bike step asked twice: retired. Open: "A 0-10 V sensor is wired into the 4-20 mA card: what does the card do?" Earlier: 2026-12-07 10:30 "cant understand the words": ASCII diagram (rule book -> vehicle boxes -> test bay gate) in chat_examples. Open Gap size 1: "Bike's box shows ???: what goes there so the gate opens?" Earlier: 2026-12-07 10:26 student asked two own questions from 1.5.3 (why trait vs plain impl; what generic function means): answered with E0308 (bay for Car only) and `bin/bay.rs` `horn_test<T: Horn>` + E0277 for Bike. Open Your move: "Wire Bike so the bay lets it in: its sound is ring ring." Earlier: 2026-12-07 10:16 student watching ▶ 1.5.3 ("wait i will watch trait vedio and come back"), sent the RedFox/Noisy slide; told as Car/Horn (`exercises/vehicle_rules/src/bin/horn.rs`). Open Gap: Truck's `get_sound` body `___` (answer `"HOOONK"`). On "done"/"watched": `score.py tick 1.5.3 --chat`. Earlier: 2026-12-07 10:20 CONCEPT traits restarted at the student's word ("i think i have stuck here at traits ... traits are default wiring explain me"): `exercises/vehicle_rules` (default `brake`, Car uses it, Truck rewires). Open: "A Bus joins and wires only its horn: what does its brake print?" (answer `brake: stop`). Next corner: default wiring cannot read `self.name`. After "done": ▶ 1.5.3 Traits (5 min), then P03 status_panel. P02 twist still parked: 2026-12-07 10:06 open ("okay i will learn whats my current score and my target"): board shown. Line 10 Catch silent twice -> teacher typed `max: 400.0`, run prints `refused 500` (P02 DONE WHEN, layer 3). TWIST open, Gap size 2: after the refusal the beam keeps burning (`refused 500` then `laser at 200 W`). Closing: line 18 `laser.power = ___;` (answer 0.0, visible in line 2 comment `Off = 0 W`). DONE WHEN: `refused 500` then `laser at 0 W`. After it: P03 status_panel needs ▶ 1.5.3 Traits (`score.py next`). Over 21 at 0 runs: on a hold offer the shortest unwatched video. Last forms: Catch, Gap.
**Deadline:** Ardan access ends **2026-12-28**. Videos first; a boss may finish later.
**Innings (student's rules, v2 2026-11-16):** chasing 2572 runs (1 run = 1 video minute; PDF / quiz 1), 1 over = 1 day ending 03:00, over 1 = 2026-11-17, last 2026-12-27. Rules in skill §11. State `notes/innings.json`, board `python tools/score.py --chat`. The weekly table in the skill only says which stage closes when.

| Scoreboard | |
|---|---|
| Chapters | 36 / 301 items · runs 138 / 2572 (5 %) |
| Pace needed | RRR 121.7 runs a day (2434 off 20 overs; 1 run = 1 video min) |
| Layers printed | 3 (build height 0.12 mm; 1 layer = 0.04 mm) |
| Bosses beaten | 0 / 9 |
| Streak | 1 day |
| Innings | innings 3 · 3 wkts · below par 2/3 · green run 0/5 · rain days 2 · last over red (`python tools/score.py`) |

PDF, quiz, exam = open it, mark complete, 1 run, no reading. The level check is the boss on `rcnc`.

## S1 · The machine in memory · Part 1 (rest) · week 1
- [x] 1.0.1–1.5.2 Modules 1-4 + Structs (done on minidb, 2026-10-16 to 10-25)
- [~] L1-L2 warm-up, no video: `struct Axis`, `new`, `move_to(&mut self)` with a limit check
- [ ] 1.5.3–1.5.4 Traits + Exercise I → L3: `trait Status` for `Axis` AND `Laser`, one `report()` for both
- [ ] 1.5.5–1.5.6 Collections + Exercise J → L4: `Vec<Axis>` (X, Z, W) + `HashMap` pin table (mini HAL)
- [ ] 1.5.7–1.5.8 Enums + Exercise K → L5: `enum DriveState` (CiA 402) + `enum Command` + `match`
- [ ] 1.5.9–1.5.10, 1.6.1–1.6.2, 0.0.1 Review, quiz, final exam, Start Here
- [ ] **BOSS M1** 5-layer build in the terminal. End state must match the real LinuxCNC sim: Z = -0.200, W = 0.400, X = 0

## S2 · Operator console · Part 2 §1 · week 1
- [ ] 2.0.1, 2.1.1–2.1.4 Intro, setup, IDE (known: skim)
- [ ] 2.1.5 Rust Fundamentals (29 min) → spot 3 things you already built
- [ ] 2.1.6–2.1.7 Console input, Create a library → `rcnc>` prompt; split into `machine` lib + `console` bin
- [ ] 2.1.8–2.1.12 Login, Enums, Structs, Vectors, HashMaps → operator login with roles (Operator / Service / Admin)
- [ ] 2.1.13–2.1.14 Serde, Hashing passwords → `machine.json` (limits, layer height), `users.json` with hashes
- [ ] 2.1.15 Start a CLI App (41 min) → `rcnc home`, `rcnc jog x 10`, `rcnc run --layers 5`
- [ ] 2.1.16–2.1.17 Review + quiz
- [ ] **BOSS M2** log in, home, jog, run a job from `job.json`; restart keeps the settings

## S3 · Shop-floor quality · Part 5 §1-2 + Part 4 · week 2
- [ ] 5.0.1, 5.1.1–5.1.4 Intro, review, quiz
- [ ] 5.2.1–5.2.6 Idiomatic, Docs, Publishing → fmt + clippy clean, `cargo doc`, licence in Cargo.toml
- [ ] 5.2.7–5.2.9 Iterators, Closures → hatch-line generator for one layer
- [ ] 5.2.10–5.2.11 Common traits → Debug / Display / Default / PartialEq / From on `Axis`, `Position`
- [ ] 5.2.12–5.2.14 Errors → `MachineError` (LimitExceeded, NotHomed, DriveFault, OxygenHigh), no `unwrap()`
- [ ] 5.2.15–5.2.18 Tests, Benchmarks → a test per command, bench the layer loop
- [ ] 5.2.19–5.2.20 Logging → event log lines
- [ ] 5.2.21–5.2.25 Threads, Channels, review, quiz → recoater thread reports "home reached"
- [ ] 4.0.1–4.1.10 Tooling → fmt, clippy, doc, audit, outdated, `cargo deny` licence allowlist
- [ ] 4.2.1–4.2.9 Code practices → floats: 5000 × 0.04 mm drift, count in whole µm; `cfg` for Linux-only parts
- [ ] 4.3.1–4.5.2 General practices, outro, final exam
- [ ] **BOSS M3** every fault is a typed error, every command has a test, clippy and deny pass

## S4 · Digital twin · Part 5 §3-6 (Rusty Engine) · week 3 · PC only (needs a window)
- [ ] 5.3.1–5.3.7 Engine, state, sprites, colliders → recoater, plate and powder as sprites
- [ ] 5.3.8–5.3.15 Keyboard, mouse, text, audio, timer → jog keys, position readout, alarm beep, layer timer
- [ ] 5.4.1–5.4.4 Road Race → code along, then reskin: the recoater sweep
- [ ] 5.5.1–5.5.6 Car Shoot → code along, then reskin: the laser spot hits scan targets
- [ ] 5.6.1–5.6.2 Review + final exam
- [ ] **BOSS M4** a window shows the 5-layer build: recoater sweeps, plate drops, laser draws

## S5 · The servo thread · Part 2 §2 · week 3
- [ ] 2.2.1–2.2.8 Threads → a 1 ms cycle thread moves the axes
- [ ] 2.2.9 Atomics → pins as atomics (how HAL pins behave)
- [ ] 2.2.10–2.2.14 Mutex, RwLock, deadlocks, lock-free, parking → shared status; "no locks in the realtime loop"
- [ ] 2.2.15–2.2.17 Channels, workers, thread pool → command queue into the motion thread
- [ ] 2.2.18–2.2.19 Affinity, Priority → what LinuxCNC does to its servo thread
- [ ] 2.2.20–2.2.23 Rayon, review, quiz → hatch all layers in parallel
- [ ] **BOSS M5** 10,000 cycles, jitter histogram printed, console stays live while axes move

## S6 · The machine on the network · Part 2 §3 · week 4
- [ ] 2.3.1–2.3.6 Async, Tokio, futures, blocking, tests → virtual drives as their own process
- [ ] 2.3.7 Handling Errors (42 min) → `thiserror` / `anyhow` on `MachineError`
- [ ] 2.3.8–2.3.9 File I/O, Network I/O → controller ⇄ drives over TCP
- [ ] 2.3.10–2.3.13 Channels, state, select, pinning → `select!` on command / tick / E-stop
- [ ] 2.3.14–2.3.15 Tracing, Databases → SQLite alarm and event log
- [ ] 2.3.16–2.3.17 Axum, Thumbnail server (72 min) → layer-preview server: each layer as a PNG
- [ ] 2.3.18–2.3.19 Review + quiz
- [ ] **BOSS M6** kill the drive process mid-build: controller faults cleanly, the event is in SQLite

## S7 · Bits on the wire · Part 2 §4-6 + Part 3 · week 5
- [ ] 2.4.1–2.4.4 unsafe, memory, Drop → laser off + drives disabled when the controller drops
- [ ] 2.4.5–2.4.8 Rc/Arc, Lifetimes, Traits, Generics → `trait Drive`, `Axis<D: Drive>` (sim ⇄ EtherCAT swap)
- [ ] 2.4.9–2.4.11 Iterators, lists, arenas → fixed buffers, no allocation in the cycle
- [ ] 2.4.12–2.4.13 Packing, From Bytes to Types → CiA 402 controlword 0x6040 / statusword 0x6041 as bytes
- [ ] 2.4.14–2.4.16 Other languages (FFI), review, quiz → one `extern "C"` function, called from C
- [ ] 2.5.1–2.5.11 Build a network service → telemetry collector: O₂ ppm, layer time, positions
- [ ] 2.6.1–2.6.2 Final review + Foundations final exam
- [ ] 3.0.1, 3.1.1–3.1.7 Next Steps → server sends "pause build" back; smaller frames
- [ ] **BOSS M7** drive words decoded bit by bit; telemetry of a whole build arrives at the server

## S8 · The machine as a service · Part 6 · week 6
- [ ] 6.0.1–6.2.17 REST service → `GET /axes`, `POST /job`, proper status codes
- [ ] 6.2.18–6.2.24 Static files, auth, layers → browser HMI page, operator token
- [ ] 6.3.1–6.3.8 Tracing → a span per layer, JSON log, OpenTelemetry
- [ ] 6.4.1 OpenAPI → API docs for the HMI
- [ ] 6.5.1–6.5.5 Configuration → `.env`, config crate, Clap
- [ ] 6.6.1–6.6.12 gRPC → command channel HMI ⇄ controller
- [ ] 6.7.1–6.7.4 WebSockets → live positions to the browser and the twin
- [ ] 6.8.1–6.10.1 Deployment, design, wrap up → Docker image beside the LinuxCNC sim
- [ ] **BOSS M8** start a build from the browser and watch it live

## S9 · Graduation · Part 7 (one webinar each Sunday)
- [ ] 7.4.1 Foundations Highlights (63 min) · Sunday 2026-11-22
- [ ] 7.1.1 Rust into your Company (56 min) · Sunday 2026-11-29
- [ ] 7.2.1 Fearless Concurrency (97 min) · Sunday 2026-12-06
- [ ] 7.3.1 1 Hour Async (74 min) · Sunday 2026-12-13
- [ ] 7.5.1 Debugging & Optimizing (61 min) · Sunday 2026-12-20
- [ ] **BOSS M9** (no video, may finish after 12-28) a Rust HAL component runs inside the real LinuxCNC Docker sim

## Tools (checked 2026-10-15)
Rust 1.96 stable + clippy + rustfmt, sqlx-cli, cargo-deny, cargo-audit, cargo-outdated,
bacon, cargo-watch, protoc 36, Docker, VS Code.

## Log
- 2026-11-15 Roadmap changed: minidb → `rcnc` (machine controller for the LinuxCNC metal-printer project). All 301 Ardan chapters mapped to 9 stages, deadline 2026-12-28. Task 10 step 1a (20 days stalled) dropped; traits come back in S1 L3 with two types. `rcnc/` created (hello world runs). Next: S1 L1.
- 2026-11-15 `rust-teacher` skill built, then rebuilt as a fixed procedure after the student's feedback (hooks must not be visible, one thing per question). Memory graph `notes/GRAPH.md`, cloud compiler setup `tools/cloud-setup.sh`, release track (Rust 1.100.0) added. First answers on `rcnc`: `{}` of 500.0 (miss), assign without `mut` (hit, named the fix), `600` into `f64` (miss). Machine left broken on line 8.
- 2026-11-17 (cloud) Layer 1 printed: the recoater refuses 900 naming the 500 wall and stays at 480. Student wrote the guard from a laser sample, repaired `Println` and the missing `let` in one step each, made the refusal print order and limit, put the wall back to 500. 0 runs (no video yet).
- 2026-11-18 (PC, morning) Traits continued the cloud chat's way: the vehicle (trait = button panel, `impl` = wiring; student's own words). The chat had never been written to git: student pasted it back; now `exercises/vehicle` (Bike misses `lights`, E0046) and `notes/chat_examples.md`. New order from the student: concept with a real-world example -> "done" -> videos -> code; cloud sessions concepts only, pushed by a Stop hook (`tools/cloud_autosync.py`). Wiring taught with 4 real corners (E0046, E0407, self, E0599). rcnc: `trait Status` + empty `impl Status for Axis`. Coach drift limit 25 -> 60 min (voice calls during the concept chat). 0 runs so far (1.5.3 not ticked: Ardan mark is baseline). Evening: no code at the student's request; impl / struct / trait told apart with a 4-step factory story; their own question "can we add features not in the rules book, where does inspect come from" answered with real runs (E0407, `rto_check`). 3 holds = WICKET 132/2. 0 runs in over 2.
- 2026-11-19 (PC) Two holds (06:35 till 18:00, back 18:23 = WICKET broken return 132/3; 18:24 till 20:00). Traits concept: RTO question open two sessions with no answer, so the teacher ran it: `fuel` added to `trait Controls`, Truck unwired -> E0046 missing `fuel`; gap left: Tata's fuel line. Session end 20:30 "cant able to sit". 0 runs in over 3.
- 2026-11-22 (PC, Sunday 20:09-22:06) Student asked for practical ideas instead of the course, then for an analysis ("tell me whats wrong with me"). Data given: machine days 15 of 16 steps answered, car-world chat 0 of 10, 0 videos since 11-16. Offered machine-only jobs (Z plate), 5-min phone videos, a fixed shift, park traits for Enums; none taken. Hold 1/3 till 22:00, then "not learning today, new plan tomorrow, bye". 0 runs in over 6.
- 2026-11-23 (PC) No lesson. Holds 10:00, 11:00, 13:00 (3 in a day = WICKET 132/7), back 18:51 (broken return, spared), 18:52 "i will come by 8" (hold 4, spared), 18:55 "will come by tommorow". The plan promised 11-22 was not given. Offered ▶ 1.5.3 Traits (6 min) and the Z plate job. 0 runs in over 7.
- 2026-11-26 (PC): hold 1/3 at 12:20 till 18:00 ("will come by evening"), back 19:23 = broken return, WICKET 132/10, ALL OUT; follow-on innings 2. At once "i will learn by tommorow". ▶ 1.5.3 link given (2nd time). 0 runs in over 10. Coach paused till 09:40.
- 2026-11-29 (PC, Sunday): student stopped the session at the open ("you currently assume how i am learning"). Facts shown, blocker picked by dialog: "Can't sit long"; asked for a scientific way to focus. Evidence-based 10-min block plan given; anchor time open. 0 runs in over 13.
- 2026-11-30 (PC, Monday 08:16) Open: P01 Catch, max-only guard lets z to -250. Student: "redraw thw innings i will come by afternoon will study"; dialog picked "Fresh innings today" and 14:00. Innings 2 redrawn at 132/3, innings 3 at 132/0 (`score.py redraw`, rule in skill §11). Hold 1/3 till 14:00.
- 2026-12-02 (PC): hold 06:30 till 18:00 (replaced at 17:43), hold 2/3 till 22:00; 19:27 bare start kept on hold; 22:20 "will come by tommorow 10" = broken return, WICKET 132/3. P01 Predict pocketed three times, no answer. 0 runs in over 16.
- 2026-12-05 (PC, 16:35) Broken return 12-04 = WICKET 132/5. Floor step at 3rd contact: teacher typed -200.0, P01 prints `z at -200`: layer 2 (0.08 mm). P02 laser frame with planted Catch (`max: 4000.0`).
- 2026-12-07 (PC, 10:06) Broken return 12-06 = WICKET 132/7. Line 10 Catch silent twice: teacher typed `max: 400.0`, P02 prints `refused 500`: layer 3 (0.12 mm). Twist open: beam stays at 200 W after a refusal. 10:20-12:50 traits restarted in the student's words; then their rule: teacher records each Ardan video and retells it as a vehicle picture (skill §15, video first). All of Module 5 captured (1.5.1-1.5.8) and drawn (`notes/img/*_video_map.png`, index `notes/lessons/README.md`); 1.5.3 ticked (138/7). No questions till the student says. On "Done": tick 1.5.4-1.5.10 (Review PDF + Quiz to be marked in Ardan).
- 2026-12-07 (PC, 13:00-19:45) Story books: Modules 2-4 (47 p); Foundations Module 1 captured, The Gate Register (57 p) + review side story (5 p); Module 2 lessons 2.16-2.20 captured, The Night Shift (21 p). Coach retired at the student's word. No ticks (Ardan marks from capture playback are not the student's). Next: Module 2 lessons 2.0-2.15.
- 2026-12-08 (PC, 17:23-22:45) Hold 17:23 till 22:00, back 19:54 (free). Module 3 plan in three books (`notes/book/f3_plan.md`); Book 7 The Service Yard (Foundations 3.0-3.5, 24 p) and Book 8 Real Work in the Yard (3.6-3.12, 35 p) captured, real runs, sent. No ticks.
- 2026-12-07 (PC, 19:50-22:05) Foundations Module 2 lessons 2.0-2.15 captured (16 videos) and told as The Day Shift (46 p, real runs, `books/5_...`). Crates core_affinity + thread-priority downloaded at the student's word: Night Shift rebuilt with real runs (`books/6_...`). All PDFs moved to `books/`. No ticks.
