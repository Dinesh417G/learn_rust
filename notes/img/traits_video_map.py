# Builds notes/img/traits_video_map.html: video 1.5.3 Traits on one page, vehicle version.
tiles = [
 ("1  TRAIT = RULE BOOK", "#e0a000", True,
  "Video: RedFox must have get_noise()",
  ["trait Horn {", "    fn get_sound(&self) -> &str;", "}", "impl Horn for Car { ... \"beep\" }"],
  "A rule says WHAT. The impl wires HOW.", "#222"),
 ("2  GENERIC FN = ONE TEST BAY", "#2e7d32", True,
  "Video: print_noise<T: Noisy>(item: T)",
  ["fn horn_test<T: Horn>(v: T) {", "    println!(\"bay hears: {}\",", "             v.get_sound());", "}"],
  "Any vehicle with the Horn rule fits.", "#222"),
 ("3  YOUR RULE ON ANY TYPE", "#1565c0", False,
  "Video: impl Noisy for u8  ->  \"BYTE!\"",
  ["impl Horn for u8 {", "    fn get_sound(&self) -> &str { \"BYTE!\" }", "}", "horn_test(5_u8);  // 5_u8 = 5 as a u8"],
  "bay hears: BYTE!   (rule or vehicle must be yours)", "#2e7d32"),
 ("4  COPY = PHOTOCOPY, ELSE HAND-OVER", "#1565c0", False,
  "Video: small stack types are copied, not moved",
  ["horn_test(swift);", "horn_test(swift);   // 2nd time: swift is gone", "#[derive(Clone, Copy)]   // opt in: now both run", "struct Car { fuel: u32 }"],
  "without Copy: E0382 use of moved value: `swift`", "#c62828"),
 ("5  PICK RULES PER VEHICLE", "#1565c0", False,
  "Video: goose, pegasus, horse pick Fly / Ride / Explode",
  ["impl Drive for Pickup {}   impl Tow for Pickup {}", "", "impl Drive for Tipper {}   impl Tow for Tipper {}", "impl Tip for Tipper { ... }"],
  "Pickup = Drive + Tow.   Tipper = Drive + Tow + Tip.", "#222"),
 ("6  RULE NEEDS RULE (supertrait)", "#1565c0", False,
  "Video: Movement -> Run -> Ride / Fly",
  ["trait Drive { ... }", "trait Tow: Drive { ... }", "// no Tow licence without the Drive licence"],
  "Tow without Drive: E0277 `Pickup: Drive` is not satisfied", "#c62828"),
 ("7  DEFAULT WIRING", "#e0a000", True,
  "Video: trait Run { fn run(&self) { \"I'm running!\" } }",
  ["trait Tow: Drive {", "    fn tow(&self) { println!(\"towing\"); }", "}", "impl Tow for Pickup {}   // gets \"towing\""],
  "Own wiring beats the default: tipper: hydraulic tip", "#2e7d32"),
 ("8  NO PARTS IN THE RULE BOOK", "#1565c0", False,
  "Video: traits cannot hold fields; use get / set methods",
  ["trait Tank { fuel: u32 }        // refused", "trait Tank { fn fuel(&self) -> u32; } // a button", "struct Car { fuel: u32 }        // the tank lives here"],
  "error: expected one of `!` or `::`, found `:`", "#c62828"),
]
W, TW, TH, G, TOP = 1200, 570, 300, 20, 90
out = [f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>body{{margin:0;background:#fff;font-family:Segoe UI,Arial,sans-serif}}</style></head><body>',
       f'<svg width="{W}" height="{TOP + 4*(TH+G)}" xmlns="http://www.w3.org/2000/svg">',
       '<style>.h{font-size:30px;font-weight:700;fill:#222}.tt{font-size:21px;font-weight:700;fill:#fff}.v{font-size:16px;fill:#666;font-style:italic}.c{font-family:Consolas,monospace;font-size:17px;fill:#e8e8e8}.r{font-family:Consolas,monospace;font-size:16px;font-weight:700}.k{font-size:15px;font-weight:700;fill:#2e7d32}</style>',
       '<text x="20" y="44" class="h">Video 1.5.3 Traits, on one page, as vehicles</text>',
       '<text x="20" y="74" font-size="18" fill="#555">Green tick = you already know it. Code and results are real runs (exercises/vehicle_rules, bin video_1_5_3).</text>']
esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
for i, (title, col, known, vid, code, res, rcol) in enumerate(tiles):
    x = G + (i % 2) * (TW + G); y = TOP + (i // 2) * (TH + G)
    out.append(f'<rect x="{x}" y="{y}" width="{TW}" height="{TH}" rx="12" fill="#fafafa" stroke="{col}" stroke-width="3"/>')
    out.append(f'<rect x="{x}" y="{y}" width="{TW}" height="44" rx="12" fill="{col}"/><rect x="{x}" y="{y+30}" width="{TW}" height="14" fill="{col}"/>')
    out.append(f'<text x="{x+16}" y="{y+30}" class="tt">{esc(title)}</text>')
    if known:
        out.append(f'<text x="{x+TW-16}" y="{y+30}" text-anchor="end" class="tt">&#10004; known</text>')
    out.append(f'<text x="{x+16}" y="{y+72}" class="v">{esc(vid)}</text>')
    out.append(f'<rect x="{x+14}" y="{y+86}" width="{TW-28}" height="{24*len(code)+20}" rx="8" fill="#272822"/>')
    for j, line in enumerate(code):
        out.append(f'<text x="{x+28}" y="{y+112+24*j}" class="c" xml:space="preserve">{esc(line)}</text>')
    out.append(f'<text x="{x+16}" y="{y+TH-22}" class="r" fill="{rcol}">{esc(res)}</text>')
out.append('</svg></body></html>')
open("notes/img/traits_video_map.html", "w", encoding="utf-8").write("\n".join(out))
