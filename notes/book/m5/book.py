"""The Road to Rustpur, Book 1: Module 5 "The Meat of Rust" (Ardan Ultimate Rust Crash Course).

Sources: the eight captured videos 1.5.1-1.5.8 (transcripts on the PC, ardan/capture), every point
kept; the Review PDF 1.5.9 as a check. Every code box is a real program in ./code, every output
box is its real run (tools/book_run.py). Build:
    python tools/book_run.py notes/book/m5/code
    python notes/book/m5/book.py
"""
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import (Book, arrow, bike, box, bus, car, cross, diamond, gate, key, lines, plane,  # noqa: E402
                     svg, text, tick, truck, waves)

b = Book("The Road to Rustpur - Module 5", HERE / "code")
C = "<code>"
_C = "</code>"


def k(s):  # inline code
    return f"<code>{s}</code>"


# ============================================================================== COVER
b.cover("The Road to Rustpur",
        "A Rust story told with vehicles. Module 5: The Meat of Rust",
        svg(700, 250,
            '<line x1="0" y1="200" x2="700" y2="200" stroke="#000" stroke-width="3"/>',
            '<line x1="0" y1="232" x2="700" y2="232" stroke="#000" stroke-width="3"/>',
            "".join(f'<line x1="{x}" y1="216" x2="{x+30}" y2="216" stroke="#000" stroke-width="3"/>' for x in range(10, 700, 60)),
            car(20, 125, 0.9), truck(190, 120, 0.9), bus(390, 120, 0.85),
            box(570, 40, 120, 150, ["RUSTPUR", "", "the", "Great", "Workshop"], size=15, bold_first=True),
            '<path d="M570,40 L630,5 L690,40" fill="#fff" stroke="#000" stroke-width="2.5"/>'),
        "Every program in this book was really run. Every dashed box is what the machine really printed.")

# ============================================================================== HOW TO READ
b.raw('<div class="chap"><div class="num">Before the road</div><h1>How to read this book</h1></div>')
b.table(["You see", "It means"], [
    ["A solid grey box", "Code that was written (a real file in notes/book/m5/code)."],
    ["A dashed box", "What the machine printed when that code ran. Never typed by hand."],
    ["The Gatekeeper", "The Rust compiler. It reads every plan before anything is built, and refuses mistakes. "
                       "It always says why, with a number like E0382."],
    ["The Old Mechanic", "Your teacher on the road. He says what the Ardan video says, in workshop words."],
    ["Your road", "A challenge the video leaves for you. No answer in the book."],
])
b.p("The book follows the eight videos of Module 5 in order. Nothing in the videos is left out. "
    "Where a video uses a word from other programming languages (class, inheritance, interface...), "
    "the word is explained first, in the Word Garage.")
b.raw(svg(700, 330,
          *[box(20 + (i % 4) * 172, 20 + (i // 4) * 150, 150, 95, [t1, t2, t3], size=13, bold_first=True)
            for i, (t1, t2, t3) in enumerate([
                ("1  The Blueprint", "video 1.5.1", "Structs"), ("2  The First Build", "video 1.5.2", "Exercise H"),
                ("3  The Rule Book", "video 1.5.3", "Traits"), ("4  The Paint Shop", "video 1.5.4", "Exercise I"),
                ("5  The Depot", "video 1.5.5", "Collections"), ("6  Filling the Depot", "video 1.5.6", "Exercise J"),
                ("7  The Selector", "video 1.5.7", "Enums"), ("8  Service Station", "video 1.5.8", "Exercise K")])],
          *[arrow(170 + (i % 3) * 172, 67, 190 + (i % 3) * 172, 67) for i in range(3)],
          *[arrow(170 + (i % 3) * 172, 217, 190 + (i % 3) * 172, 217) for i in range(3)],
          '<path d="M610,115 L610,135 L95,135 L95,165" fill="none" stroke="#000" stroke-width="2" marker-end="url(#ar)"/>',
          arrow(610, 265, 610, 300), text(610, 318, "Rustpur: the whole map", 13, weight="bold")))

# ============================================================================== PROLOGUE
b.chapter("Prologue", "The Village", "Words you need before the videos (not in the videos; added for you)",
          "Arun was a driver from a small village. Every morning he drove the same road, and every evening he dreamed "
          "of a machine that would drive itself, without a hand on the wheel. One day an old mechanic stopped at his "
          "village. 'Machines that think are built with words,' he said, 'and the words have rules. Walk with me to "
          "Rustpur, and I will show you the rules, one town at a time.' Arun put the key in his pocket and followed.")

b.scene("A program is a route sheet",
        "A program is a list of steps the machine follows from top to bottom, like a route sheet. "
        "It cannot guess. It does exactly what is written.",
        svg(700, 120,
            box(10, 30, 110, 55, ["START"], bold_first=True, r=27),
            box(150, 30, 140, 55, ["fill the tank"]), box(320, 30, 140, 55, ["drive 40 km"]),
            box(490, 30, 110, 55, ["park"]), box(625, 30, 70, 55, ["END"], r=27),
            arrow(120, 57, 148, 57), arrow(290, 57, 318, 57), arrow(460, 57, 488, 57), arrow(600, 57, 623, 57)))

b.scene("A variable is a labelled box",
        f"{k('let speed = 40;')} puts 40 in a box labelled <i>speed</i>. A box can only be changed later if it is "
        f"marked {k('mut')} (mutable = changeable). Without {k('mut')} the box is sealed.",
        svg(700, 150,
            box(40, 30, 160, 80, ["speed", "40"], size=18, bold_first=True), text(120, 135, "let speed = 40;", 14, mono=True),
            box(270, 30, 160, 80, ["fuel  (mut)", "30 -> 40"], size=18, bold_first=True, dash=True),
            text(350, 135, "let mut fuel = 30;", 14, mono=True),
            '<rect x="500" y="30" width="160" height="80" rx="8" fill="url(#hatch)" stroke="#000" stroke-width="2"/>',
            box(520, 50, 120, 40, ["sealed"], size=15), text(580, 135, "no mut: cannot change", 14)))

b.scene("A type is the shape of the nozzle",
        "Every value has a type: whole numbers (" + k("u32") + ", " + k("i32") + ", " + k("u8") + "), "
        "text (" + k("String") + ", " + k("&str") + "), yes/no (" + k("bool") + ")... A box made for numbers will not "
        "take text, just as a petrol tank will not take a diesel nozzle. The Gatekeeper checks this before anything runs.",
        svg(700, 110,
            box(30, 25, 170, 60, ["box fuel: u32", "(numbers only)"], bold_first=True),
            box(330, 25, 150, 60, ['"full"', "(text: &str)"], bold_first=True), arrow(480, 55, 210, 55, "does not fit", lx=345, ly=18),
            cross(270, 55)),
        code="p_type", out="p_type")

b.scene("A function is a switch: the window switch",
        "Pressing the window switch does one job. You can give it something (how far to open) and it can hand "
        "something back (a message). Writing the switch = defining the function. Pressing it = calling it.",
        svg(700, 150,
            text(70, 30, "INPUT", 13, weight="bold"), box(10, 45, 120, 55, ["50 %"], size=16),
            arrow(130, 72, 220, 72, "give"),
            box(225, 30, 230, 85, ["fn open_window", "(the switch)", "does the job"], size=15, bold_first=True),
            arrow(455, 72, 545, 72, "hand back"),
            text(625, 30, "OUTPUT", 13, weight="bold"), box(550, 45, 145, 55, ["window open 50%"], size=14),
            text(340, 140, "fn open_window(percent: u32) -> String", 15, mono=True)),
        code="p_function", out="p_function",
        after="Inside a function, the last line without a semicolon is what the switch hands back.")

b.raw('<div class="chap"><div class="num">Prologue</div><h1>The Word Garage</h1>'
      '<div class="video">Words the videos use from other programming languages, each with its vehicle</div></div>')
b.scene("Class, object and inheritance (other lands)",
        "In many other languages (Java, C++, Python) you build from a <b>class</b>: a blueprint plus its switches. "
        "A thing built from it is an <b>object</b>. With <b>inheritance</b> a child class gets everything its parent "
        "class has, and adds more: a Truck class could be 'a Car, plus axles'. This makes a family tree. "
        "<b>Rust has no classes and no inheritance.</b> It uses structs (chapter 1) and traits (chapter 3) instead.",
        svg(700, 230,
            box(260, 10, 180, 50, ["class Vehicle", "wheels, horn"], size=13, bold_first=True),
            box(80, 100, 180, 50, ["class Car", "+ seats"], size=13, bold_first=True),
            box(440, 100, 180, 50, ["class Truck", "+ axles"], size=13, bold_first=True),
            box(80, 175, 180, 50, ["class SportsCar", "+ turbo"], size=13, bold_first=True),
            arrow(320, 60, 200, 98, "child of"), arrow(380, 60, 500, 98, "child of"), arrow(170, 150, 170, 173),
            text(560, 200, "a family tree:", 14, italic=True), text(560, 218, "children inherit everything", 14, italic=True)))
b.table(["Word in the videos", "Vehicle picture", "In one line"], [
    ["object-oriented", "a factory that builds only from family trees", "a style of building with classes; people argue what it means"],
    ["interface", "the charging-plug standard", "a list of what must exist; every car that follows it fits every charger. Rust: trait"],
    ["composition over inheritance", "clip-on badges instead of a family tree", "give each vehicle the abilities it needs, one by one"],
    ["generic", "one test bay that fits any vehicle with the right papers", "code written once for many types; written with " + k("&lt;T&gt;")],
    ["compiler", "the Gatekeeper", "reads the whole plan, refuses mistakes, then builds the program"],
    ["standard library", "the toolbox that comes with every new car", "ready-made parts: Vec, HashMap, Option, File..."],
    ["package / crate", "a parts kit from another workshop", "code someone else wrote that you can add"],
    ["macro (name with !)", "a stamp that writes code for you", k("println!") + ", " + k("vec!") + ", " + k("format!")],
    ["stack / heap", "glovebox / warehouse", "stack: small, fixed size, fast. heap: big, can grow, reached by an address"],
    ["move / Copy", "handing over the car / handing over a photocopy", "chapter 3"],
    ["null / nil", "an empty glovebox nobody warned you about", "Rust has none; it uses Option (chapter 7)"],
    ["exception", "an alarm that jumps out of the middle of the road", "Rust has none; it uses Result (chapter 7)"],
    ["switch / case", "the gear selector", "pick one road by value. Rust: match. (PLC: CASE)"],
    ["C, Haskell, Ruby", "other countries with their own road rules", "the videos compare Rust to them; you do not need them"],
    ["constant time", "the key cabinet: one look, however many keys", "the time does not grow with the number of items"],
    ["IO", "the loading dock: files, network, keyboard", "where things can go wrong, so Result is used a lot"],
])
b.wisdom("Every journey starts with words. Learn the words, and the road starts to speak.")

# ============================================================================== CHAPTER 1
b.chapter("Chapter 1 · Video 1.5.1", "The Blueprint", "Structs (3 min 15 s)",
          "The first town had a drawing office. Blueprints hung on every wall. 'In other lands,' said the Old "
          "Mechanic, 'they build from classes. Here, in Rust, we build from structs. A struct is a blueprint: it "
          "lists the parts. The real cars are built from it.'")

b.scene("A struct is the blueprint, the cars are built from it",
        f"The keyword {k('struct')}, then the name in CapitalCamelCase ({k('Car')}, {k('RedFox')}), then curly "
        "braces with the fields: each field has a name and a type, separated by commas. A struct can have "
        "<b>fields</b> (parts), <b>methods</b> (switches) and <b>associated functions</b> (the factory gate).",
        svg(700, 175,
            box(10, 20, 220, 130, ["struct Car {", "  plate: String,", "  fuel: u32,", "}"], size=15, mono=True, anchor="start", fill="#f2f2f2"),
            text(120, 168, "the blueprint (one)", 13, italic=True),
            arrow(235, 85, 330, 55, "build"), arrow(235, 85, 330, 125),
            car(340, 15, 0.8), text(400, 92, "plate TN01, fuel 0", 13, mono=True),
            car(520, 90, 0.8), text(580, 167, "plate TN02, fuel 50", 13, mono=True)))

b.scene("The comma after the last field",
        "You may end the last field with a comma too. Then adding a field later touches only one line: "
        "the Gatekeeper does not complain about a missing comma, and the change list (the diff) stays clean. "
        "Many Rust lists allow this.",
        svg(700, 110,
            box(20, 10, 250, 90, ["  plate: String,", "  fuel: u32,", "+ colour: String,"], size=14, mono=True, anchor="start"),
            text(300, 50, "only the + line is new", 15, anchor="start", italic=True),
            text(300, 75, "(no going back to add a comma)", 15, anchor="start", italic=True)))

b.scene("Building by hand: every field, every time",
        "Building a car straight from the blueprint is simple but long: you must name every field and give it a "
        "value. Forget one, and the Gatekeeper stops you.",
        svg(700, 120,
            box(20, 15, 260, 90, ["build sheet", "plate: TN02", "fuel: ______"], size=15, bold_first=True),
            arrow(285, 60, 420, 60, "to the gate"), gate(440, 30, open_=False, label="E0063"),
            text(600, 55, "missing field", 15, weight="bold"), text(600, 75, "fuel", 15, weight="bold")),
        code="s1_build", out="s1_build")
b.scene("The Gatekeeper refuses a half-filled sheet", code="s1_missing", out="s1_missing",
        out_label="THE GATEKEEPER SAYS (real run)")

b.scene("impl: the workshop next to the blueprint",
        f"What a car can <i>do</i> is written in a separate block: {k('impl Car { ... }')}. Inside it, two kinds of "
        f"things. A function with <b>no self</b> is an <b>associated function</b> (other languages: class method): it "
        f"belongs to the blueprint, not to a car. The usual one is {k('new')}: the factory gate that builds a car "
        f"with default values. A function that starts with a form of <b>self</b> is a <b>method</b>: a switch on a "
        f"car that already exists. Inside the impl, {k('Self')} (capital S) is just another name for {k('Car')}: "
        f"shorter, and the idiomatic way.",
        svg(700, 230,
            '<rect x="5" y="5" width="690" height="220" rx="12" fill="none" stroke="#000" stroke-width="2" stroke-dasharray="8,5"/>',
            text(350, 28, "impl Car { ... }   the workshop", 15, weight="bold"),
            box(20, 50, 190, 110, ["FACTORY GATE", "fn new(plate) -> Self", "no self:", "no car exists yet"], size=13, bold_first=True),
            arrow(210, 105, 280, 105, "builds"),
            car(290, 70, 0.75, "swift"),
            arrow(410, 105, 470, 105),
            box(475, 45, 205, 165, ["SWITCHES ON THE CAR", "(methods)", "report(&self)", "  looks at the car", "refuel(&mut self, l)",
                                    "  changes the car"], size=13, bold_first=True)))
b.scene("Calling them: :: into the blueprint, . into the car",
        f"{k('::')} is the scope operator: it reaches <i>into a type or a module</i>, the same operator you used in "
        f"{k('use std::fs::File')}. {k('Car::new(...)')} goes into the blueprint office. "
        f"The dot reaches <i>into a value</i>: read or set a field ({k('swift.fuel = 5')}), press a switch "
        f"({k('swift.refuel(30)')}), as in most languages.",
        svg(700, 120,
            box(20, 20, 200, 70, ["Car", "(the blueprint office)"], size=14, bold_first=True),
            text(120, 112, "Car::new(...)", 16, mono=True, weight="bold"),
            car(330, 25, 0.75, ""), text(390, 112, "swift.refuel(30)", 16, mono=True, weight="bold"),
            box(520, 20, 170, 70, ["::  = into a type", ".   = into a value"], size=14, mono=True, anchor="start")),
        code="s1_impl", out="s1_impl")

b.scene("Some form of self: look, change, or take",
        "Methods always take some form of self first. Three forms, three hands:",
        svg(700, 150,
            box(10, 15, 215, 95, ["&self", "LOOK at the car", "(read the gauges)"], size=15, bold_first=True),
            box(242, 15, 215, 95, ["&mut self", "CHANGE the car", "(needs let mut)"], size=15, bold_first=True),
            box(475, 15, 215, 95, ["self", "TAKE the car", "(it is handed over; ch. 8)"], size=15, bold_first=True),
            text(350, 138, "the switch decides which hand it needs", 14, italic=True)))
b.scene("Changing a car that is not mut", code="s1_nomut", out="s1_nomut", out_label="THE GATEKEEPER SAYS (real run)")

b.scene("No struct inheritance",
        "In a course for another language, this is where class inheritance would be taught. Here the talk is "
        "short: <b>Rust has no struct inheritance.</b> Is Rust object-oriented, then? That question starts "
        "arguments, because there is no single agreed meaning. Why no inheritance? Because Rust chose a better "
        "way to solve the problem inheritance was meant to solve: <b>traits</b> (chapter 3).",
        svg(700, 140,
            box(20, 15, 170, 50, ["struct Car"], bold_first=True), box(20, 85, 170, 50, ["struct Truck: Car ?"], bold_first=True),
            arrow(105, 83, 105, 67), cross(105, 75, 20),
            text(230, 45, "no family tree", 15, anchor="start", weight="bold"),
            text(230, 70, "instead: badges (traits)", 15, anchor="start"),
            text(230, 92, "clipped onto any vehicle", 15, anchor="start"),
            truck(480, 30, 0.85), box(600, 0, 90, 30, ["Horn"], size=13, r=14), box(600, 36, 90, 30, ["Tow"], size=13, r=14)),
        code="s1_inherit", out="s1_inherit", out_label="THE GATEKEEPER SAYS (real run)")
b.wisdom("A blueprint is not a car. But without the blueprint, no car is ever the same twice.")

# ============================================================================== CHAPTER 2
b.chapter("Chapter 2 · Video 1.5.2", "The First Build", "Exercise H: Structs (6 min 20 s). His Polygon is our Truck; sides are axles.",
          "'Now you build one,' said the Old Mechanic, and he handed Arun an empty sheet. 'Stop here and try it "
          "yourself first. Then come back, and we will go through it together.' Arun built a truck in five steps, "
          "and after every step he showed it to the Gatekeeper: cargo build.")
b.raw(svg(700, 200,
          *[box(10 + i * 138, 20, 125, 110, rows, size=12, bold_first=True) for i, rows in enumerate([
              ["STEP 1", "the parts list", "struct Truck", "name, axles,", "ready"],
              ["STEP 2", "the factory gate", "fn new(name)", "-> Self", "axles 2, ready"],
              ["STEP 3", "build one", "Truck::new(", '"Tata"', ".to_string())"],
              ["STEP 4", "a sorting switch", "class(&self)", "match on", "axles"],
              ["STEP 5", "add an axle", "add_axle(", "&mut self)", "x 3 in a loop"]])],
          *[arrow(135 + i * 138, 75, 146 + i * 138, 75) for i in range(4)],
          *[text(72 + i * 138, 152, "cargo build", 12, mono=True) for i in range(5)],
          *[tick(72 + i * 138, 175, 10) for i in range(5)]))
b.p(f"Step 2 details: inside the impl, {k('Self')} instead of the name. Shorthand: when the field and the variable "
    f"have the same name, {k('name')} alone means {k('name: name')} (rust-analyzer's quick fix can change it for you). "
    f"No semicolon on the last line: the new truck is handed back. Step 3: {k('\"Tata\"')} is a borrowed string slice "
    f"({k('&str')}); {k('.to_string()')} turns it into the {k('String')} that {k('new')} wants. "
    f"Step 4: {k('&self')} is short for {k('self: &Self')}.")
b.scene("The whole truck", code="h_truck", out="h_truck")
b.scene("Step 4: match is a sorting gate",
        "The truck rolls up; the gate looks at the number of axles and sends it down one lane. "
        f"A match must cover <b>every</b> possible value, and a {k('u32')} has billions of them. "
        f"{k('_')} is the wildcard lane: everything not listed above it. "
        f"His tip: every arm ends in {k('.to_string()')}; write it once, after the whole match, instead.",
        svg(700, 200,
            truck(5, 70, 0.6), arrow(115, 95, 175, 95),
            diamond(250, 95, 150, 90, ["self.axles", "= ?"]),
            *[arrow(325, 95, 470, 22 + i * 46, str(n), lx=400, ly=40 + i * 40) for i, n in enumerate(["2", "3", "4", "_ (rest)"])],
            *[box(475, 5 + i * 46, 160, 36, [w], size=14) for i, w in enumerate(['"light"', '"medium"', '"heavy"', '"road train"'])]))
b.scene("Leaving out the _ lane", code="h_nowild", out="h_nowild", out_label="THE GATEKEEPER SAYS (real run)",
        after="The Gatekeeper lists the numbers nobody handles: 0 to 1, and 5 up to the largest u32.")
b.road("Your road (the video leaves these for you)", [
    "Challenge 1: move the Truck struct and its impl into lib.rs; put pub in front of what main needs; add use lines. Same output.",
    "Challenge 2: make axles private again (remove pub) and add a method axles() that returns it (a getter); use it in main."])
b.wisdom("Build a little, check a little. The Gatekeeper is kinder to small steps.")

# ============================================================================== CHAPTER 3
b.chapter("Chapter 3 · Video 1.5.3", "The Rule Book", "Traits (5 min 5 s)",
          "In the third town every vehicle wore badges. A small sign hung at the town gate: 'Horn: you must be able "
          "to sound.' 'This is a trait,' said the Old Mechanic. 'In other lands they call it an interface. A trait "
          "does not say how; it says what must be there. Each vehicle wires it its own way.'")

b.scene("The rule and the wiring",
        f"A trait lists required behaviour: methods a type must have if it wants the badge. Rust prefers "
        f"<b>composition over inheritance</b>: no family tree, just the badges each type needs. "
        f"(The video: {k('trait Noisy')} with {k('get_noise')}, a {k('RedFox')} that says meow.)",
        svg(700, 175,
            box(240, 5, 220, 65, ["trait Horn  (the rule)", "fn get_sound(&self) -> &str;"], size=13, bold_first=True, fill="#eee"),
            arrow(300, 72, 120, 100, "wired by"), arrow(400, 72, 560, 100, "wired by"),
            car(55, 100, 0.8, ""), text(115, 172, 'impl Horn for Car: "beep"', 13, mono=True),
            truck(480, 95, 0.8, ""), text(560, 172, 'impl Horn for Truck: "HOOONK"', 13, mono=True)))

b.scene("Why bother? Because now one bay fits all: the generic function",
        f"Car could have its own {k('get_sound')} without any trait. The reason for the trait: once the rule exists, "
        f"you can write <b>one</b> function for <b>every</b> type that keeps it. {k('fn horn_test&lt;T: Horn&gt;(v: T)')} "
        f"reads: 'T is any type, as long as it has the Horn badge'. Inside, only what the rule promises can be used.",
        svg(700, 170,
            car(5, 20, 0.6), truck(5, 95, 0.6), bike(150, 60, 0.6),
            arrow(95, 40, 300, 75), arrow(115, 115, 300, 90), arrow(225, 85, 300, 120, ""),
            gate(310, 55, open_=True), text(322, 150, "badge Horn?", 13, weight="bold"),
            box(450, 20, 230, 60, ["horn_test<T: Horn>", "one bay for all"], size=14, bold_first=True, mono=True),
            tick(470, 110), text(560, 115, "Car, Truck: in", 14, anchor="start"),
            cross(470, 145, 12), text(560, 150, "Bike: no badge", 14, anchor="start")),
        code="t_horn", out="t_horn")
b.scene("A Bike without the badge", code="t_bike", out="t_bike", out_label="THE GATEKEEPER SAYS (real run)")

b.scene("Badges on anything, if one side is yours",
        "You can put any trait on any type, as long as the trait <b>or</b> the type is defined in your own package. "
        f"So your rule can go on built-in types ({k('u8')}, one byte) or types from other packages; and your structs "
        f"can wear any trait, built-in or from a package.",
        svg(700, 175,
            box(170, 5, 250, 30, ["", ""], size=1, fill="#fff", sw=0),
            text(245, 25, "type is YOURS", 13, weight="bold"), text(445, 25, "type is NOT yours", 13, weight="bold"),
            text(80, 75, "rule is YOURS", 13, weight="bold"), text(80, 145, "rule NOT yours", 13, weight="bold"),
            box(160, 40, 170, 60, ["Horn for Car"], size=13), tick(310, 60, 9),
            box(360, 40, 170, 60, ["Horn for u8"], size=13), tick(510, 60, 9),
            box(160, 110, 170, 60, ["Copy for Car"], size=13), tick(310, 130, 9),
            box(360, 110, 170, 60, ["Copy for u8", "(both foreign)"], size=13), cross(510, 130, 9)),
        code="t_u8", out="t_u8",
        after=f"{k('5_u8')} uses a <b>type suffix</b>: it says this 5 is a u8. The video uses this spot as an example of "
              f"when a suffix helps. In our real run the Gatekeeper also worked it out without the suffix, because "
              f"only u8 wears the badge:")
b.scene("Without the suffix (real run)", code="t_nosuffix", out="t_nosuffix", keep=(11, 13))

b.scene("The special badge Copy: a photocopy instead of the car",
        "Normally, giving a value to a function <b>moves</b> it: the car itself drives into the bay and is gone from "
        "your yard. A type with the <b>Copy</b> badge is copied instead. That suits small values that live entirely "
        "on the stack (the glovebox): numbers, floats, bools already have Copy. Anything that uses the heap "
        "(the warehouse, like String) cannot be Copy. Your own type can opt in, if all its parts are Copy. "
        "(More in Ultimate Rust 2.)",
        svg(700, 150,
            text(170, 20, "no Copy: MOVE", 15, weight="bold"),
            car(20, 40, 0.6), arrow(110, 60, 200, 60, "drives in"), box(210, 35, 110, 50, ["bay"]),
            text(80, 125, "yard: empty", 14, italic=True),
            text(530, 20, "Copy: PHOTOCOPY", 15, weight="bold"),
            car(380, 40, 0.6), arrow(470, 60, 560, 60, "copy goes"), box(570, 35, 110, 50, ["bay"]),
            text(440, 125, "yard: still there", 14, italic=True)))
b.scene("Twice into the bay, without Copy", code="t_move", out="t_move", out_label="THE GATEKEEPER SAYS (real run)")
b.scene("With Copy", code="t_copy", out="t_copy")

b.scene("Where traits shine: abilities instead of a family tree",
        "The video's game: a goose, a pegasus and a horse. Two can fly, two can be ridden, two explode. A family "
        "tree cannot sort that out cleanly; badges can. Our version: three vehicles, three abilities, each vehicle "
        "picks its two.",
        svg(700, 215,
            text(260, 22, "Fly", 15, weight="bold"), text(400, 22, "Float", 15, weight="bold"), text(540, 22, "Drive", 15, weight="bold"),
            plane(10, 35, 0.55), waves(10, 80, 90, 3), text(175, 65, "Seaplane", 14, weight="bold"),
            tick(260, 60), tick(400, 60), cross(540, 60, 10),
            plane(10, 100, 0.55), text(175, 130, "Flying car", 14, weight="bold"),
            tick(260, 125), cross(400, 125, 10), tick(540, 125),
            car(15, 160, 0.5), waves(10, 196, 90, 3), text(175, 190, "Amphibian", 14, weight="bold"),
            cross(260, 185, 10), tick(400, 185), tick(540, 185)),
        code="t_abilities", out="t_abilities")

b.scene("Traits can inherit from traits (supertraits)",
        "Structs have no inheritance, but traits do: a trait can require another trait first. The video draws a "
        "tree with Movement at the root, Run under it, and so on; and a separate Damage tree with Explode under it. "
        "A horse that wears Ride and Explode must also wear every trait above them: Movement, Run, Damage.",
        svg(700, 170,
            box(40, 10, 150, 45, ["Move"], bold_first=True), box(40, 105, 150, 45, ["Tow: Move"], bold_first=True),
            arrow(115, 103, 115, 57, "needs", lx=150, ly=85),
            box(280, 10, 150, 45, ["Damage"], bold_first=True), box(280, 105, 150, 45, ["Crash: Damage"], bold_first=True),
            arrow(355, 103, 355, 57, "needs", lx=390, ly=85),
            truck(500, 60, 0.75, ""), text(565, 30, "wears Tow + Crash,", 13), text(565, 48, "so also Move + Damage", 13)),
        code="t_super", out="t_super")
b.scene("Tow without Move", code="t_super_missing", out="t_super_missing", out_label="THE GATEKEEPER SAYS (real run)")

b.scene("Default wiring",
        "A trait can carry default behaviour: in the rule, end the method with a block { ... } instead of a "
        "semicolon. A type that is happy with it simply does not write that method. A type that writes its own "
        "overrides the default. (The video: a Robot wears Run without writing run, so robot.run() prints "
        "'I'm running' from the default.)",
        svg(700, 130,
            box(230, 5, 240, 55, ["trait Brake", "default: \"brake: stop\""], size=13, bold_first=True, fill="#eee"),
            car(60, 70, 0.6, ""), text(105, 125, "takes the default", 13, italic=True), arrow(280, 62, 150, 75),
            box(470, 75, 200, 45, ["Train: own wiring"], size=13), arrow(420, 62, 540, 73)),
        code="t_default", out="t_default")

b.scene("One gotcha: no fields in a trait",
        "A trait cannot hold fields (data). That may come one day, if someone finds the right way. Until then: "
        "put getter and setter methods in the trait, and let each type wire them to its own field.",
        code="t_field", out="t_field", out_label="THE GATEKEEPER SAYS (real run)")
b.scene("The workaround: a getter and a setter", code="t_getter", out="t_getter")
b.wisdom("A badge does not tell you how a vehicle works. It tells you what you can trust it to do.")

# ============================================================================== CHAPTER 4
b.chapter("Chapter 4 · Video 1.5.4", "The Paint Shop", "Exercise I: Traits (6 min 5 s). His hats are our cars.",
          "At the paint shop the rule on the wall said: 'Everything here must be able to tell its colour.' "
          "'Try it alone first,' said the Old Mechanic, 'then we will do it together.' The cars came in three sizes, "
          "and then, to Arun's surprise, plain numbers came in to be painted too.")
b.raw(svg(700, 120,
          *[box(5 + i * 117, 20, 105, 80, rows, size=12, bold_first=True) for i, rows in enumerate([
              ["1a", "the rule", "Paint"], ["1b", "Car's", "wiring"], ["1c", "the given", "code runs"],
              ["2", "the rule", "on i32"], ["3", "function", "-> rule"], ["CHALLENGE", "fortune", "(yours)"]])],
          *[arrow(110 + i * 117, 60, 120 + i * 117, 60) for i in range(5)]))
b.scene("1a, 1b, 1c: the rule, Car's wiring, the given code",
        f"1a: the rule ends with a semicolon, because it is the definition, not the wiring. 1b: the same method, "
        f"now with a body. Tip: rust-analyzer's <b>quick fix</b> writes the empty method for you (VS Code on Windows: "
        f"Ctrl+.  RustRover: Alt+Enter). The colour is a match with ranges: {k('0..=5')} means 0 to 5 including both "
        f"ends, {k('6 | 7')} means 6 or 7. The match gives a {k('&str')}; one {k('.to_string()')} at the end makes the "
        f"String, and without a semicolon it is the tail expression that is handed back. 1c: the given code only "
        f"tests 1a and 1b; it should print red, green, blue.",
        svg(700, 130,
            car(10, 20, 0.7, "size?"), arrow(115, 45, 175, 45),
            diamond(255, 45, 150, 80, ["self.size"]),
            arrow(330, 45, 470, 15, "0..=5", lx=400, ly=18), arrow(330, 45, 470, 60, "6 | 7", lx=400, ly=50), arrow(330, 45, 470, 105, "_", lx=400, ly=92),
            box(475, 0, 130, 32, ['"red"'], size=14), box(475, 45, 130, 32, ['"green"'], size=14), box(475, 90, 130, 32, ['"blue"'], size=14)),
        code="i_step1", out="i_step1")
b.scene("2: the same rule on a plain number",
        f"{k('impl Paint for i32')}: even numbers orange, odd purple, using the given {k('is_even')} function. "
        f"{k('self')} here is {k('&i32')} (a reference to the number), but {k('is_even')} wants an {k('i32')}: "
        f"{k('*self')} reaches through the reference. Because i32 is Copy, the number is copied into is_even and "
        f"self is still ours.",
        code="i_step2", out="i_step2")
b.scene("3: the loose function becomes a rule",
        f"Comment out {k('is_even')}. Make {k('trait EvenOdd')} with {k('fn is_even(&self) -> bool;')}, wire it for "
        f"i32 by copying the old logic ({k('*self % 2 == 0')}), and call {k('self.is_even()')}. The dot does the "
        f"{k('*')} for us: that is a nice thing about methods. An awkward function became a method that is nice to use.",
        code="i_step3", out="i_step3")
b.road("Your road", [
    "Challenge: write fn fortune&lt;T: Paint&gt;(item: T) that prints \"The color I see in your future is ...\" "
    "and call it with a car and with 2. (The same shape as horn_test in chapter 3.)"])
b.wisdom("When a loose tool keeps getting lost, hang it on the vehicle itself.")

# ============================================================================== CHAPTER 5
b.chapter("Chapter 5 · Video 1.5.5", "The Depot", "Collections (3 min 15 s). All of them are in the standard library.",
          "Rustpur's depot was full of order. Rows of numbered bays, a cabinet of keys, a car-wash line, a convoy, "
          "a list of banned plates, an ambulance lane, a board that always stayed sorted. 'Each one holds many "
          "things,' said the Old Mechanic. 'Choose the right one, and the work is easy.'")

b.scene("Vec: one row of numbered bays",
        f"A vector holds many values of <b>one</b> type, in a row, next to each other in memory. It is what other "
        f"languages call a list or an array, and it is by far the most used collection. The type goes in angle "
        f"brackets: {k('Vec&lt;&amp;str&gt;')}. It works like a stack: {k('push')} parks at the end, {k('pop')} takes "
        f"the last one out and hands it back. Because the bays sit side by side, you can go straight to a bay by "
        f"number (index), starting from <b>0</b>.",
        svg(700, 150,
            *[box(20 + i * 120, 30, 110, 70, [] , fill="#fff") for i in range(4)],
            *[text(75 + i * 120, 125, f"bay {i}", 14, weight="bold") for i in range(4)],
            car(28, 48, 0.68), car(148, 48, 0.68), car(268, 48, 0.68),
            arrow(560, 50, 400, 50, "push: in at the end", lx=560, ly=40),
            arrow(400, 85, 560, 85, "pop: out from the end", lx=560, ly=110)))
b.scene("Index out of range: the machine stops (panic)",
        "Ask for a bay that does not exist, and Rust stops the program with a panic. That is far more helpful than "
        "handing you garbage. So check the length (len) before you index.",
        code="c_panic", out="c_panic", out_label="THE MACHINE SAYS (real run: it stops)")
b.scene("vec! and the toolbox of methods",
        f"When you already know the values, the {k('vec!')} macro (small v, with !) writes the row at once. A Vec "
        f"has a huge toolbox: insert, remove, split, splice, sort, repeat, binary search... all in the standard library.",
        code="c_vec", out="c_vec")

b.scene("HashMap: the key cabinet",
        f"A HashMap stores <b>values by key</b>. You choose two types: the key and the value "
        f"(video: a u8 key and a bool value; ours: a plate and litres). Other languages call it a dictionary. "
        f"The whole point: insert, look up and remove by key in <b>constant time</b>, one look however many keys "
        f"hang there. {k('remove')} (and {k('get')}) hand back an <b>Option</b>: Some(value), or None when the "
        f"hook is empty (chapter 7). There are also methods to get references to values and to walk through the "
        f"keys, the values, or both, to read or to change.",
        svg(700, 140,
            '<rect x="10" y="10" width="420" height="120" rx="8" fill="#f2f2f2" stroke="#000" stroke-width="2"/>',
            key(30, 30, 1, "TN01"), text(65, 95, "40 l", 15, weight="bold"),
            key(170, 30, 1, "TN02"), text(205, 95, "300 l", 15, weight="bold"),
            key(310, 30, 1, "?"), text(345, 95, "(empty)", 14, italic=True),
            box(460, 15, 230, 110, ["get(\"TN02\") -> Some(300)", "remove(\"TN09\") -> None", "insert(key, value)"],
                size=13, mono=True, anchor="start")),
        code="c_map", out="c_map")

b.scene("The other collections, one picture each",
        "",
        svg(700, 300,
            box(5, 5, 340, 90, ["VecDeque: the car-wash line", "in and out at BOTH ends, fast", "(a ring buffer: a roundabout)",
                                "the rest is slower than Vec"], size=12, bold_first=True),
            box(355, 5, 340, 90, ["LinkedList: a convoy, nose to tail", "quick to add or remove where you stand",
                                  "slow at almost everything else", "rarely used, but there"], size=12, bold_first=True),
            box(5, 105, 340, 90, ["HashSet: the banned-plates list", "each plate once, no repeats",
                                  "fast set operations", "(in both lists? in either?)"], size=12, bold_first=True),
            box(355, 105, 340, 90, ["BinaryHeap: the ambulance lane", "pop always gives the BIGGEST first",
                                    "own priorities: the crate", "priority-queue"], size=12, bold_first=True),
            box(5, 205, 690, 90, ["BTreeMap / BTreeSet: the board that is always sorted",
                                  "the same jobs as HashMap / HashSet, built on a tree instead of hashes",
                                  "choose them only when the keys or values must always stay in order"], size=12, bold_first=True)),
        code="c_others", out="c_others")
b.wisdom("A good depot is not the biggest one. It is the one where you find the key in one look.")

# ============================================================================== CHAPTER 6
b.chapter("Chapter 6 · Video 1.5.6", "Filling the Depot", "Exercise J: Collections. His item, animal, container, material are our four vehicles.",
          "Four vehicles waited outside: a swift, a tata, a volvo, a pulsar. 'Park them in one row,' said the Old "
          "Mechanic. 'Try it yourself first.' And Arun learned the hardest lesson of the depot: once a vehicle is "
          "parked, its old key no longer opens it.")
b.raw(svg(700, 110,
          *[box(5 + i * 140, 15, 125, 80, rows, size=12, bold_first=True) for i, rows in enumerate([
              ["1", "park all four", "push / vec!"], ["2", "count them", "len()"], ["3", "ask the depot", "depot[1]"],
              ["4", "sort the row", "needs mut"], ["5", "check each", "for loop"]])],
          *[arrow(130 + i * 140, 55, 143 + i * 140, 55) for i in range(4)]))
b.p("Four ways to make a String, all used here: " + k('String::from("swift")') + ", " + k('"tata".to_string()') + ", "
    + k('"volvo".to_owned()') + ", " + k('"pulsar".into()') + ".")
b.scene("1, the long way: Vec::new and push",
        f"The type {k('Vec&lt;String&gt;')} need not be written: the Gatekeeper works it out. The row must be "
        f"{k('mut')} to push into it. It works, but it is long.",
        code="j_push", out="j_push")
b.scene("1 to 5, the short way: vec!",
        f"{k('vec![...]')}: square brackets with all the starting items. One line, and the compiler can usually "
        f"make it faster than many push calls. Same output.",
        code="j_depot", out="j_depot")
b.scene("3: the depot owns its vehicles",
        "This is the important one. A collection <b>owns</b> its values. When a String goes into the Vec, it is "
        "moved: the old name (truck) is empty now. Ask the depot instead: the truck went into bay 1 (item went to "
        "bay 0). The video's line prints 'What does the fox say?'",
        svg(700, 120,
            key(20, 30, 1.2, "truck"), arrow(110, 45, 260, 45, "handed over"),
            box(270, 10, 250, 75, ["depot (owner now)", "bay 0 swift   bay 1 tata ..."], size=13, bold_first=True),
            text(70, 100, "old key: opens nothing", 13, italic=True), cross(40, 45, 10)),
        code="j_moved", out="j_moved", out_label="THE GATEKEEPER SAYS (real run)")
b.scene("4: sort needs mut",
        "Sorting moves the vehicles around, so it needs changing access. Without mut:",
        code="j_sortmut", out="j_sortmut", out_label="THE GATEKEEPER SAYS (real run)",
        after="With mut, the last line of the depot run above is in alphabetical order.")
b.scene("5: the for loop, and what goes inside { }",
        f"{k('for v in depot')} walks the row and uses it up: fine, the depot is not needed afterwards. Inside the "
        f"format string, {k('{v}')} works only with a plain name. For an expression, leave {k('{}')} empty and put "
        f"the expression after the comma.",
        code="j_format", out="j_format")
b.scene("An expression inside { }", code="j_format_bad", out="j_format_bad", out_label="THE GATEKEEPER SAYS (real run)")
b.road("Your road", [
    "Challenge 1: make a vector named buffer with 1024 zeroes using vec!, on one line.",
    "Challenge 2: with a for loop and indexing, set each entry to its index times 2 (buffer[0] = 0, buffer[1] = 2, ...)."])
b.wisdom("What you hand over, you no longer hold. Know where your things are parked.")

# ============================================================================== CHAPTER 7
b.chapter("Chapter 7 · Video 1.5.7", "The Selector", "Enums (about 7 min)",
          "Beside every bay stood a selector with four lamps: empty, parked, charging, blocked. Only one lamp was ever "
          "lit. 'This,' said the Old Mechanic, 'is an enum. And two enums you will meet on every road in Rust: the "
          "glovebox that may be empty, and the job card that may say failed.'")

b.scene("An enum: one state at a time, and each state may carry data",
        f"Keyword {k('enum')}, the name in CapitalCamelCase, the variants in a block. Used plain, it is like an enum in "
        f"C. Its real power: a variant can carry data. A variant can have no data, one value, a tuple of values, or "
        f"an anonymous struct. The value is exactly one variant at a time. (Like a tagged union in C, only much "
        f"better; like algebraic data types in Haskell.) Enums can also have functions, methods, even traits "
        f"(Ultimate Rust 2).",
        svg(700, 170,
            box(10, 10, 680, 150, [], fill="#fff"),
            *[box(25 + i * 167, 40, 150, 90, rows, size=13, bold_first=True, fill=("#ddd" if i == 2 else "#fff"))
              for i, rows in enumerate([["Empty", "no data"], ["Parked(String)", "one value"],
                                        ["Charging(String,", "u32)", "a tuple"], ["Blocked{from,to}", "a struct"]])],
            text(350, 30, "enum Bay: only ONE lamp lit at a time", 14, weight="bold"),
            text(350, 150, "lit now: Charging(\"KA05\", 80)", 13, mono=True)),
        code="e_enum", out="e_enum")

b.scene("Option<T>: the glovebox",
        f"{k('Option')} is a <b>generic</b> enum from the standard library, used everywhere. {k('T')} in angle "
        f"brackets means any type (any name works, but T or another capital letter is the Rust habit). It has two "
        f"variants: {k('Some(value)')}, the glovebox holds something; {k('None')}, it is empty. Where other languages "
        f"reach for null or nil, Rust uses Option. Option, Some and None need no use line: they are in the "
        f"<b>prelude</b>, the list of things always in scope. The type is usually worked out for you. "
        f"{k('is_some()')} and {k('is_none()')} answer yes or no. An Option can be walked like a Vec of 0 or 1 items. "
        f"It has over 40 helper methods: worth reading.",
        svg(700, 120,
            box(30, 20, 200, 80, [], fill="#fff"), '<path d="M30,20 L60,0 L260,0 L230,20" fill="#fff" stroke="#000" stroke-width="2"/>',
            key(90, 45, 1.2, ""), text(130, 118, 'Some("TN09")', 15, mono=True, weight="bold"),
            box(400, 20, 200, 80, [], fill="#fff"), '<path d="M400,20 L430,0 L630,0 L600,20" fill="#fff" stroke="#000" stroke-width="2"/>',
            text(500, 66, "(nothing)", 15, italic=True), text(500, 118, "None", 15, mono=True, weight="bold")),
        code="e_option", out="e_option",
        after="The Gatekeeper's warning is real too: looping over an Option works, but it suggests if let as easier to read.")

b.scene("if let: a gate that asks one question",
        f"{k('if let Some(plate) = spare { ... }')}: if the pattern matches, the condition is true and {k('plate')} "
        f"exists inside the block. If not, the block is skipped. Handy for one variant; for all variants at once, use match.",
        svg(700, 110,
            diamond(150, 55, 200, 90, ["Some(plate)?"]),
            arrow(250, 55, 420, 30, "yes: plate exists here", lx=335, ly=22), box(425, 10, 260, 40, ["block runs"], size=14),
            arrow(250, 55, 420, 85, "no", lx=335, ly=88), box(425, 65, 260, 40, ["skipped"], size=14, dash=True)))

b.scene("match: the gear selector (like CASE in your PLC)",
        "match is like switch in C or case in Ruby. A lone _ is the wildcard: anything else. Put it last: arms are "
        "checked top to bottom, so nothing after _ is ever reached. An arm can be any expression: a block, a "
        "function call, a plain value. All arms must give the same type. If the match's value goes into a let, "
        "put a semicolon after the closing brace. If nobody uses its value, the arms give the unit type () and "
        "Rust lets you leave the semicolon off.",
        svg(700, 150,
            diamond(110, 75, 190, 110, ["gear"]),
            arrow(205, 75, 400, 20, "0", lx=300, ly=30), arrow(205, 75, 400, 75, "1 | 2", lx=300, ly=70), arrow(205, 75, 400, 130, "_ (last!)", lx=300, ly=125),
            box(405, 3, 180, 34, ['"neutral"'], size=14), box(405, 58, 180, 34, ['"slow"'], size=14), box(405, 113, 180, 34, ['"fast"'], size=14),
            text(640, 80, "top", 13), text(640, 98, "to", 13), text(640, 116, "bottom", 13), arrow(640, 125, 640, 140)),
        code="e_match", out="e_match")
b.scene("_ first: the other arms are never reached", code="e_unreachable", out="e_unreachable")
b.scene("Arms that give different types", code="e_armtypes", out="e_armtypes", out_label="THE GATEKEEPER SAYS (real run)")

b.scene("Result<T, E>: the job card from the garage",
        f"Result is for anything that may succeed or fail: {k('Ok(T)')} carries what you wanted, {k('Err(E)')} carries "
        f"why not. The two types are independent. <b>There are no exceptions in Rust, only results.</b> Result is "
        f"marked {k('#[must_use]')}: dropping one silently is a warning. Rust wants you to look at every possible "
        f"error and choose what to do. Anything with IO (files, network) can fail, so Result is everywhere there.",
        svg(700, 125,
            box(20, 10, 190, 100, ["JOB CARD", "File::open", '"logbook.txt"'], size=14, bold_first=True),
            arrow(210, 60, 330, 25), arrow(210, 60, 330, 95),
            box(335, 5, 350, 42, ["Ok(file)   the job is done"], size=14, anchor="start"),
            box(335, 75, 350, 42, ["Err(e)   why it failed"], size=14, anchor="start", dash=True)))
b.scene("A Result dropped on the floor", code="e_unused", out="e_unused")
b.scene("What to do with a Result: four choices",
        "",
        svg(700, 175,
            box(250, 5, 200, 40, ["a Result"], size=15, bold_first=True),
            *[arrow(350, 47, 90 + i * 173, 85) for i in range(4)],
            *[box(5 + i * 173, 88, 165, 82, rows, size=12, bold_first=True) for i, rows in enumerate([
                ["unwrap()", "Ok: the value", "Err: CRASH"], ["expect(\"note\")", "the same, and your", "note is in the crash"],
                ["is_ok() / is_err()", "check first,", "then unwrap safely"], ["match", "Ok(x) => ...", "Err(e) => ..."]])]))
b.scene("unwrap on an Err", code="e_unwrap", out="e_unwrap", out_label="THE MACHINE SAYS (real run: it crashes)")
b.scene("expect on an Err: your own note in the crash", code="e_expect", out="e_expect",
        out_label="THE MACHINE SAYS (real run: it crashes)",
        after="Sometimes crashing is what you want. Either way, you choose.")
b.scene("Check first, or match fully", code="e_result", out="e_result")
b.wisdom("An empty glovebox is not a problem. Not knowing it might be empty is.")

# ============================================================================== CHAPTER 8
b.chapter("Chapter 8 · Video 1.5.8", "The Service Station", "Exercise K: Enums. His fruit, cake and snacks are our keys, engines and services.",
          "The last stop before Rustpur was a service station. A spare key in a glovebox, an engine that started "
          "only with the right key, and a price board: wash, fuel, repair. 'Five steps,' said the Old Mechanic. "
          "'You know every tool now. Try first, then we go together.'")
b.raw(svg(700, 110,
          *[box(5 + i * 140, 15, 125, 80, rows, size=12, bold_first=True) for i, rows in enumerate([
              ["1", "is_some +", "unwrap"], ["2", "inspect", "with if let"], ["3", "Result in", "a match loop"],
              ["4", "enum Service", "3 kinds"], ["5", "price(self)", "a method"]])],
          *[arrow(130 + i * 140, 55, 143 + i * 140, 55) for i in range(4)]))
b.scene("1 and 2: the spare key",
        f"1: if the Option is Some, unwrap it and print it (the video: apple). The value can go inside the format "
        f"string as {k('{plate}')}. 2: {k('inspect')} takes an {k('Option&lt;&amp;str&gt;')}, returns nothing, and uses "
        f"if let: with None it does nothing; with Some it prints. He first writes the function inside main to read "
        f"the instructions, then moves it out, where it belongs.",
        code="k_step1_2", out="k_step1_2")
b.scene("3: the engine that needs key 1",
        f"The given function ({k('do_math')}, ours {k('start_engine')}) returns {k('Result&lt;i32, String&gt;')}: Ok "
        f"with a number, or Err with a message. Loop over the keys, match each result: Ok(x) prints the number, "
        f"Err(msg) prints the message. One sad face, and 100.",
        svg(700, 100,
            box(10, 15, 90, 65, ["keys", "0, 1"], size=14, bold_first=True),
            arrow(100, 45, 200, 45), box(205, 15, 190, 65, ["start_engine(key)"], size=14, mono=True),
            arrow(395, 35, 470, 20), arrow(395, 60, 470, 75),
            box(475, 2, 215, 36, ["Ok(100)"], size=14), box(475, 58, 215, 36, ["Err(\"...:(\")"], size=14, dash=True)),
        code="k_step3", out="k_step3")
b.scene("4 and 5: the price board",
        f"4: {k('enum Service')} (his Snack): {k('Wash')} with no data (Apple), {k('Fuel(u8)')} with one value in a "
        f"tuple (Cookies), {k('Repair { tyres, oil }')} with an anonymous struct of two bools (Sandwich). Enums go "
        f"outside main. if let can pull the data out of one variant. 5: {k('impl Service')} with "
        f"{k('price(self) -> u8')}: it takes the order itself (ownership) and matches on it. Wash always 5; fuel 2 per "
        f"litre; repair 10, plus 1 with tyres, plus 2 with oil.",
        svg(700, 120,
            box(10, 10, 220, 100, ["Wash", "no data", "$5"], size=15, bold_first=True),
            box(240, 10, 220, 100, ["Fuel(18)", "a tuple: litres", "2 x 18 = $36"], size=15, bold_first=True),
            box(470, 10, 220, 100, ["Repair{tyres,oil}", "a struct of 2 bools", "10 + 0 + 2 = $12"], size=15, bold_first=True)),
        code="k_step4_5", out="k_step4_5")
b.road("Your road", [
    "Challenge 1: add a method is_wash(&self) -> bool to Service (his is_apple): true only for the Wash variant.",
    "Challenge 2: put the three services in a vector, loop over it, and use match instead of the if let lines. Same output."])
b.wisdom("Every road has two endings: the one you hoped for, and the other one. Write down both.")

# ============================================================================== EPILOGUE
b.chapter("Epilogue", "Rustpur", "Module 5 on one page",
          "When Arun reached the Great Workshop, he looked back down the road and saw it all at once: the blueprints, "
          "the badges, the depot, the selectors. 'You did not learn eight things,' said the Old Mechanic. 'You learned "
          "one machine, from eight sides.' Arun took the key out of his pocket. The next road was already waiting.")
b.raw(svg(700, 500,
          box(20, 10, 200, 70, ["STRUCT", "the blueprint", "fields"], size=13, bold_first=True),
          box(250, 10, 200, 70, ["IMPL", "factory gate new (::)", "switches &self / &mut self (.)"], size=12, bold_first=True),
          box(480, 10, 200, 70, ["NO INHERITANCE", "no family tree", "-> badges"], size=13, bold_first=True),
          arrow(220, 45, 248, 45), arrow(450, 45, 478, 45),
          box(250, 115, 200, 80, ["TRAIT", "the rule book (badge)", "default wiring, supertraits", "no fields: getters"], size=12, bold_first=True),
          arrow(580, 82, 450, 130),
          box(480, 115, 200, 80, ["GENERIC fn", "<T: Horn>", "one bay for every", "badge-wearer"], size=12, bold_first=True),
          arrow(450, 155, 478, 155),
          box(20, 115, 200, 80, ["COPY", "photocopy, not move", "small stack values"], size=12, bold_first=True),
          arrow(248, 155, 222, 155),
          box(20, 230, 320, 100, ["VEC  a row of bays (one type)", "push / pop / [i] from 0 / vec! / len", "panic if the bay does not exist",
                                 "the depot OWNS what it holds"], size=12, bold_first=True),
          box(360, 230, 320, 100, ["HASHMAP  the key cabinet", "insert / get / remove by key, constant time",
                                  "+ VecDeque, LinkedList, HashSet,", "BinaryHeap, BTreeMap, BTreeSet"], size=12, bold_first=True),
          arrow(350, 332, 350, 383, "pop / get / remove hand back an Option", lx=530, ly=362),
          box(20, 385, 210, 90, ["ENUM", "one state at a time", "variants carry data"], size=13, bold_first=True),
          box(245, 385, 210, 90, ["OPTION<T>", "Some(x) / None", "the glovebox, no null"], size=13, bold_first=True),
          box(470, 385, 210, 90, ["RESULT<T, E>", "Ok(x) / Err(e)", "the job card, no exceptions"], size=13, bold_first=True),
          arrow(230, 430, 243, 430), arrow(455, 430, 468, 430),
          text(350, 495, "all three are read with match (every lane) or if let (one lane)", 14, italic=True)))
b.wisdom("The road does not end at the workshop. It begins there.")

out_dir = HERE
b.render(out_dir / "module5_story.html", (HERE.parents[2] / "books" / "2_crash_course_module_5.pdf"),
         pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
print("pdf:", (HERE.parents[2] / "books" / "2_crash_course_module_5.pdf"))
