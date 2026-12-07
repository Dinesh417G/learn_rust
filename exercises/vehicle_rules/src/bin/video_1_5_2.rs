// ▶ 1.5.2 Exercise H (Polygon), retold as a truck being built (captured video, 2026-12-07).
// His steps: 1 the struct, 2 impl + `new`, 3 call it with `::`, 4 `shape(&self)` with
// match, 5 `increment_sides(&mut self)` three times. Challenges (lib.rs + pub, getter) are
// left for the student, as in the video.

// Step 1: the parts list. Trailing comma "so I don't need to remember the line before".
struct Truck {
    name: String,
    axles: u32,
    ready: bool,
}

// Step 2: give it behaviour.
impl Truck {
    // Associated fn: no self. Returns `Self` (= Truck inside the impl).
    // `name` alone = `name: name` (shorthand). No semicolon: the value is returned.
    fn new(name: String) -> Self {
        Self { name, axles: 2, ready: true }
    }

    // Step 4: `&self` is short for `self: &Self`. match must cover every number: `_` = the rest.
    // His tip: `.to_string()` once after the whole match, not on every arm.
    fn class(&self) -> String {
        match self.axles {
            2 => "light",
            3 => "medium",
            4 => "heavy",
            _ => "road train",
        }
        .to_string()
    }

    // Step 5: `&mut self` to change a field. Returns nothing.
    fn add_axle(&mut self) {
        self.axles += 1;
    }
}

fn main() {
    // Step 3: name the struct, `::`, then new. "Tata" is a &str: .to_string() makes a String.
    let mut truck = Truck::new("Tata".to_string());
    println!("I see a {}-axle truck named {}!", truck.axles, truck.name);
    println!("The truck named {} is {}", truck.name, truck.class());

    for _ in 0..3 {
        truck.add_axle();
        println!("The truck now has {} axles: {}", truck.axles, truck.class());
    }
    let _ = truck.ready;
}
