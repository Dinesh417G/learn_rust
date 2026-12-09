# Memory graph

What the student knows, how firmly, and which question shapes get answers. The teacher
updates it after every answer (rules: `rust-teacher` skill, §8). Colours: green = firm
(3), amber = used and mostly right (2), red = shaky (1), grey = not met yet (0).

```mermaid
graph LR
  var["let / mut / const"]:::s3 --> own["ownership: move"]:::s2
  var --> num["number types: no silent conversion"]:::s2
  num --> cast["as casts"]:::s2
  num --> fmt["printing floats with {}"]:::s2
  var --> fnn["functions, tail value"]:::s2
  fnn --> flow["if as value, loop, for, ranges"]:::s2
  var --> strs["String vs &str"]:::s1
  own --> clone["clone"]:::s3
  own --> copy["Copy types"]:::s2
  own --> bor["& borrow"]:::s2
  bor --> bmut["&mut: one writer"]:::s2
  var --> st["struct, fields"]:::s3
  st --> impl["impl, new, &self, &mut self"]:::s2
  bmut --> impl
  st --> dbg["derive Debug"]:::s2
  impl --> tr["traits"]:::s2
  tr --> gen["generic fn T: Trait"]:::s1
  tr --> dft["default methods"]:::s1
  st --> vec["Vec"]:::s0
  vec --> map["HashMap"]:::s0
  st --> en["enum + match"]:::s0
  en --> opt["Option / Result"]:::s0
  fnn --> modu["mod, pub, use"]:::s2
  classDef s3 fill:#2e7d32,color:#fff
  classDef s2 fill:#f9a825,color:#000
  classDef s1 fill:#c62828,color:#fff
  classDef s0 fill:#9e9e9e,color:#fff
```

## Nodes
| Node | Strength | Last | Evidence, in order | Bring it back as |
|---|---|---|---|---|
| let / mut / const | 3 | 11-17 | E0384 on 10-20; on 11-15 called the E0594 error before the run and named `mut` on the `let` line; 11-17 wrote `pos=900.0;` without `let` (E0425), fixed it at once from the sample | every new axis |
| number types | 2 | 11-16 | 10-25 ran `u8 + u16` before guessing; 11-15 expected `x.max = 600` to work on an `f64` ("a"). CODESYS habit: INT to LREAL is automatic; 11-16 wrote `600.0` unaided from the gap | layer counter (u32) times 0.04 |
| as casts | 2 | 10-25 | `port as u8` gave 202, then widened the right way | µm to mm |
| printing floats | 2 | 11-16 | expected `500.0`, got `500`; 11-16 predicted `480` for `{}` of 480.0 | Z after one layer |
| functions | 2 | 10-20 | tail value, E0308 when `;` added | `in_limits` |
| if / loop / for | 2 | 11-16 | `1..=len` off by one found at runtime; 11-16 wrote the guard in ST shape: `if x.pos=<480.0 then {println!(..) else(println!(..)` (`then`, `=<`, `else(`, first `{` never closed). Idea right: accept / reject message; repaired it in four single steps, all hits (`else{}`, `}`, `<=`, "Remove then"); 11-17 asked for a sample, then wrote the guard with the move inside the accepting branch (`let pos`, `if pos<=x.max {x.pos=pos;}`) | layer loop |
| String vs &str | 1 | 10-25 | asked again what a string literal is | axis names, fault text |
| ownership: move | 2 | 10-25 | thought a moved value is "empty", then predicted E0382 correctly | who owns the drive |
| clone | 3 | 10-25 | predicted the output exactly | copy of a position |
| Copy | 2 | 10-25 | missed on u8, got it in the quiz | passing `pos` |
| & borrow | 2 | 10-25 | `save(&stored)` unaided | `report(&axis)` |
| &mut | 2 | 10-25 | E0499 right after changing the guess; E0502 without a guess | `move_to(&mut axis)` |
| struct | 3 | 11-16 | wrote one on 10-25; read a struct literal on 11-15; 11-16 called E0609 before the run: "We are not having pos variable" | Axis, Laser |
| impl / methods | 2 | 10-25 | wrote `set(&mut self)` unaided | `move_to` |
| derive Debug | 2 | 10-25 | E0774 when put above `use` | print an Axis |
| traits | 2 | 12-07 | idea only (4-20 mA rule); no code; a one-type trait step stalled for 20 days; cloud chat (pasted 11-18): vehicle example `trait Controls { fn honk(&self); fn lights(&self); }` for Car/Truck, inspect bay `fn inspect(v: &impl Controls)`, E0277 on `5`. Asked "how we can use trait in more useful ways" before coding, then of `&impl Controls`: "I can't properly understand what is what"; landed via `fn show(pos: f64)` side by side. 11-18 teacher wrote `trait Status` + empty impl in rcnc; 11-18 evening: "i still don't understand the concept the impl", asked for it with no code; then "does struct also have impl block", "We are learning about trait right?", "trait is similar to struct right" (trait and struct not yet told apart) | Axis + Laser, one `report`; 12-07 own words "traits are rules like every vechile should have a horn,break ... traits are default wiring" (hit), asked why trait vs plain impl and what generic means, landed with pictures (4-20 mA card, with/without), "okay perfect now i understood"; no trait code typed yet | P03 status_panel |
| generic fn `<T: Trait>` | 1 | 12-07 | met through the test bay picture + E0599 / E0277 runs; not typed yet | fortune (1.5.4 challenge) |
| default methods | 1 | 12-07 | named it first ("default wiring"); shown with brake / tow | Laser off as default |
| mod / pub / use | 2 | 10-22 | E0603 on a private `use` | S2 lib + bin split |
| Vec, HashMap, enum, Option | 0 | 12-07 | shown only: videos 1.5.5-1.5.8 retold as pictures (depot, key cabinet, parking bays, service station); nothing typed yet | P04 axes, P05 pins, P06 drive |

## How this student thinks
- Types first in the CODESYS way: `NAME : TYPE := value`, implicit numeric conversion, `LEN(x)`.
- Runs before guessing about half the time. A guess asked as one short thing gets given.
- Offers their own fix or variation when the step is concrete. That is the moment to follow.
- Words do not land for layout or abstract ideas; a run or a picture does.
- 11-22: "i still cant able to continue to the course give me some practical ideas to focus on", after 4 days of concept-only chat in the car world with every closing silent or turned aside. The machine days (11-16, 11-17) were all answered.
- 11-22 (during the hold): "i am not learning from this kind of this tell me whats wrong with me". Both trait stalls had one type only: a trait with nothing to share has no visible job. Concrete before abstract.
- 12-07: "i cant able to watch the vedio and understand it feel alienated likely he teaches in differen prespective". Videos retold as vehicle pictures (skill §15, `notes/lessons/README.md`) got own questions and "okay perfect now i understood". Pictures beat words: "cant understand the words", "image please".
- Analogies that worked: one coil one writer; read-only HMI tag; the 4-20 mA rule; CASE state machine. CODESYS INTERFACE did not.

## Closing forms tried
| Date | Form | Outcome | Note |
|---|---|---|---|
| 2026-12-09 | Gap (P03 line 27, 2nd ask) | turned aside: "Do the repair" | teacher typed `self.power`; layer 4 |
| 11-15 | Predict, three lettered options (`{}` of 500.0) | answered | miss |
| 11-15 | Predict, three lettered options (assign without `mut`) | answered | hit |
| 11-15 | Two-part ask ("which word, which line") | answered with their own idea | gave the fix plus a second variant |
| 11-15 | Teacher ran a variant the student did not mean (`let x = 600`) | turned aside | "not like that": run their idea as typed |
| 11-15 | Predict, two lettered options (`600` into `f64`) | answered | miss |
| 11-15 | Fork with three lettered options incl. "both", right after a miss, on a thing not seen yet (`as f64`) | turned aside | left the step, wrote feedback instead. Said: "some parts of the question turn me aside", "I still know I am hooked" |
| 11-16 | Gap (`x.max = ____;`), repair after a miss | answered | float right (`600.0`); typed `X.max` (phone capital) → E0425, names are case-sensitive |
| 11-16 | Why, size 0 ("Which letter does line 8 need?") | answered | hit: `x`; machine runs, prints `X travels 600` |
| 11-16 | Bet (`x.pos = 480.0;` builds or not) | answered with their own idea | hit, gave the reason: "We are not having pos variable" |
| 11-16 | Your move ("Write the line that gives it one.") | answered | hit: sent the whole struct with `pos:f64,` |
| 11-16 | Broken ("What does line 8 need between its braces?") | answered | hit on the field (`pos:450.0`, own start value, name changed to "x"); sent the line without `;` → syntax error |
| 11-16 | Why, size 0 ("What is missing at the caret?") | answered | hit: "; needed to be there" |
| 11-16 | Predict (`{} at {}` of name, pos) | answered | hit on the value: "X at 480" (real: `x at 480`; the name is lowercase since their own line 8, phone capital in the answer) |
| 11-16 | Your move, size 3, wrapped in a story ("operator slips a digit ... Send it there.") | turned aside | "What should I need to do": the order was not clear enough as a task. Shrunk to a Gap on the same line |
| 11-16 | Gap (`x.pos = ____;` for 900) | answered | hit: `x.pos=900.0` (float unaided again; sent the whole line, no `;`, taken as the gap in the given frame) |
| 11-16 | Why ("What in the program checked that move?") | answered with their own idea | skipped "nothing" and went to the fix: "Weather we need an if condition" |
| 11-16 | Your move with a frame ("Write the `if` line") | answered with their own idea | miss on syntax, wrote a full if/else with two messages instead of the framed line; compares against 480.0, not `x.max` |
| 11-16 | Broken, size 0 ("What replaces the `(` after `else`?") | answered | hit: `else{}` |
| 11-16 | Gap, size 0 (closing `}` before `else`) | answered | hit: `}` |
| 11-16 | Fork, two lines (`=<` / `<=`) | answered | hit: "2" |
| 11-16 | Broken, size 0 ("Which word on line 12 does Rust not know?") | answered | hit: "Remove then" |
| 11-16 | Why ("Which line put it there before your check ran?") | answered with their own idea | did not name line 11; proposed "after x at 900 put the if condition" (move the check below the print). Run as typed: order of output changes, axis still at 900 |
| 11-18 | (meta) student: "check with git it has teaching me trait in a different way so you continue from there on" | answered with their own idea | switched the shift to the course's Exercise I file; Gap on the trait signature pending |
| ~11-17 (cloud) | Your move ("Write the rule for rcnc: trait Status with one button named report") x3 | turned aside | asked for the concept / more uses each time; never written. Retired till 11-25 |
| 11-18 | Broken, size 3 ("What goes on line 13 so the button prints `x at 480`?"), frame typed by the teacher | turned aside | asked why the chat was not synced, then to stay on the vehicle example first |
| 11-18 | Catch, size 0 (Bike impl without `lights`, E0046: "Line 21. What did I leave out?") | answered with their own idea | "the trait is the button the implementaion block is the wiring ... explain me easily": asked for the concept in full before code; new order recorded (skill §13) |
| 11-18 | Bet in the concept world ("Truck wires its horn as `fn honk(&self, loud: bool)`: does it still get into the bay?") | turned aside | left as pocket over two holds, no answer; shown again with code at 21:00: "Wait no code i still don't understand the concept the impl i don't till now so teach me" |
| 11-18 | Predict in words, concept world ("A Bus ... never went to the workshop: what can it do?") | answered with their own idea | asked instead: "We are taking about trait right, does struct also have impl block" (saw impl as part of the trait) |
| 11-18 | Predict in words ("Bus ... only a fuel gauge, no panel job: what happens at the bay?"), reworded once, pocket over a hold | turned aside | "We are learning about trait right?", then "Okay trait is similar to struct right" |
| 11-18 | Fork-shaped, size 0 ("Which one carries Swift's name plate: the struct or the trait?") | turned aside | "Nope tell the example with car": wants the whole story, not a check |
| 11-18 | Predict, size 0, after the 4-step car story ("Which step gave Swift its beep?") | answered with their own idea | skipped it, asked: "can we add additional features which are not in the rules book, where does this inspect comes from" (first question that builds on the picture instead of asking for it again) |
| 11-18 | Predict in the car world ("The RTO bay wants to read the fuel gauge too: what must happen to the rulebook?") | silence | asked 11-18 22:35 and 11-19 18:23, both followed by a hold; teacher ran it 11-19 18:43 (E0046 missing `fuel` on Truck) |
| 11-19 | Your move in the car world, size 3, answer visible ("Tata's tank holds 300 l: write its fuel line.") | silence | asked 11-19 18:43 and 11-20 09:19, both followed by a hold; teacher wired it 11-20 10:09 |
| 11-20 | Predict, size 1, car world ("Tata rolls through rto_check: what are its two lines?") | silence | asked 11-20 10:09 and 18:23, both followed by holds; 11-21 no session; 11-22 student asked for practical ideas instead, car world closed |
| 11-22 | Your move, size 3, rcnc, line 18 shown ("Bring up the plate: write Z's line under line 18, top wall 0.0, parked at 0.0.") | turned aside | "nope give the anylisis i have been a tough studen how you will correct tough student". Given: machine 11-16/17 = 16 closings, 15 answered; car world 11-18/20 = 10 closings, 0 answered as asked (3 came back as own questions); 0 videos since 11-16. Proposed: video -> machine -> explanation only at a compiler stop |
| 11-22 | Yes/no on the order flip ("Switch the order to video, then machine ...?") | turned aside | "nope i am not learning as i sopposed to be how many days left": asked for the deadline instead |
| 11-24 | Pocket ("The plate starts at 0 and drops 0.04 per layer: where is it after 5 layers?") | silence | hold till 18:00 never returned (broken-return wicket); given again reworded 11-25 15:00 with a new hold |
| 11-25 | Pocket, reworded ("Plate starts at 0, drops 0.04 each layer. Five layers done: where is it?") | silence | hold till 18:00 broke again (wicket 132/9). 11-26 12:20 "will come by evening": no 3rd Pocket; the 6-min video link given instead |
| 11-26 | Pocket (▶ 1.5.3 Traits, 6 min, link only) | silence | hold till 18:00, back 19:23 (broken return, ALL OUT), then "i will learn by tommorow"; link given a 2nd time, never a 3rd |
| 11-27 | Predict, size 1, rcnc (teacher wrote the Z plate loop for 4 layers: "Layer 5: where is z?") | silence | first machine closing since 11-22; 2 min later "will come by 10 clock" (hold till 22:00), left as the pocket; silence (not back; 11-29 session stopped at the open) |
| 11-29 | Dialog (AskUserQuestion), meta: blocker + next step, facts shown first, no interpretation | answered | first meta answer since 11-22: "Can't sit long"; "explore any scientific way to focus my mind to it". A pick-list got what open chat questions did not |
| 11-29 | Your move ("Line 15: write the guard that moves z to `order` or refuses it.") | silence | hold till 22:00, broken return |
| 11-30 | Catch, size 1 ("Line 15 lets -250 through: which wall does it never check?") | silence | teacher typed the max-only guard | hold till 14:00, back 15:08 (broken return) |
| 11-30 | Catch, size 0, 2nd contact, lines 11 + 15 shown ("Line 15 only asks `z.max`: which field from line 11 does it never ask?") | silence | 3rd contact 12-01: teacher typed `order >= z.min &&` |
| 12-01 | Predict, size 1, P01 (teacher typed the min check into line 15; "Order -250 is next: where does z stand after it?") | silence | answer: -0.04 (refused). Hold till 22:00 not returned |
| 12-02 | Pocket, same Predict reworded, given at 06:30 with hold till 18:00 | silence | 2nd contact; if silent again, teacher shows the run (no 3rd ask) |
| 12-02 | Pocket, new angle, 17:43 and 21:xx ("Plate at -0.04, operator orders -250 three times: how many moves?") | silence | 22:20 "will come by tommorow 10", hold broken (WICKET 132/3). Next contact: teacher shows the run, one gap |
| 12-03 | Gap, size 2, P01 run shown first (`[-0.04, -250.0, 10.0, ____]` "Put the floor into the gap.") | silence | 3 min later "i will come by 10 pm" (hold 1/3 till 22:00) |
| 12-03 | Pocket, Bet, for hold till 22:00 ("Order exactly -200: moves or refused?") | silence | answer: moves; broken return 22:00 (WICKET 132/4) |
| 12-04 | Broken, size 1, P01 line 14 `floor` -> E0425 ("Line 14: what number goes where `floor` stands?") | turned aside | 1 min later "i will come by 10pm today" (hold 1/3 till 22:00) |
| 12-04 | Pocket, for hold till 22:00 ("The plate floor is 200 mm below the top: what number stands in for `floor`?") + ▶ 1.5.5 link | silence | broken return 22:00 (WICKET 132/5); 12-05 teacher typed -200.0, P01 done |
| 12-05 | Catch, size 1, P02 (planted `max: 4000.0` on a 400 W laser, run shows `laser at 500 W`: "Line 10. What did I do?") | turned aside | "bye" 1 min later; answer visible in line 2 comment (400 W); next contact: 2nd ask, new wording |
| 12-05 | Pocket, for hold till 22:00 ("Rated 400 W: what number belongs in line 10's `max`?") + ▶ 1.5.5 link | silence | 2nd contact; held all 12-06, broken return (WICKET 132/7); 12-07 teacher typed 400.0, P02 layer 3 |
| 12-07 | Gap, size 2, P02 twist (line 18 `laser.power = ___;`, beam still 200 W after `refused 500`; answer in line 2 comment) | pending | student opened with "whats my current score and my target" |
| 12-07 | (student asked) traits concept restart, own words: "traits are rules like every vechile should have a horn,break ... traits are default wiring" | answered with their own idea | P02 Gap parked; concept Predict "Bus wires only its horn: what does its brake print?" pending |
| 12-07 | Gap (Truck `get_sound` body) | answered with their own idea | student watched 1.5.3 and sent 2 slides with own questions (why trait vs plain impl; generic fn); Your move "Wire Bike so the bay lets it in" pending |
| 12-07 | Your move ("Wire Bike so the bay lets it in") | turned aside | "can you expanin me in diagram cant understand the words": words too heavy; diagram given, Gap on Bike's ??? box |
| 12-07 | Gap ("Bike's box shows ???") | turned aside | own question "why trait rule is required"; answered with 4-20 mA card + E0599; Bike step retired (asked twice) |
| 12-07 | Predict, PLC world ("0-10 V sensor into the 4-20 mA card: what does the card do?"), asked twice (text + picture) | turned aside | "image please", then "show me": teacher showed the answer + Bike wired; Your move Bus pending |
| 12-07 | Your move ("A Bus joins the depot: wire its horn, sound PAAP") | turned aside | own question: with vs without trait; pictures work better than words (asked for image twice today) |
| 12-07 | Gap (Bus `get_sound` body, 2nd ask) | turned aside | "i cant able to watch the vedio and understand it feel alienated": asked for the whole video retold as vehicles; retired |
