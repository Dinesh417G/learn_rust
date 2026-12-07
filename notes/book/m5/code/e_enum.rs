// A bay can be in exactly ONE of these states at a time.
enum Bay {
    Empty,                          // no data
    Parked(String),                 // one value: the plate
    Charging(String, u32),          // a tuple: plate + percent
    Blocked { from: u32, to: u32 }, // an anonymous struct: closed hours
}

fn describe(b: &Bay) -> String {
    match b {
        Bay::Empty => "empty".to_string(),
        Bay::Parked(plate) => format!("{plate} parked"),
        Bay::Charging(plate, pct) => format!("{plate} charging {pct}%"),
        Bay::Blocked { from, to } => format!("blocked {from}:00-{to}:00"),
    }
}

fn main() {
    let bays = [
        Bay::Empty,
        Bay::Parked("TN01".to_string()),
        Bay::Charging("KA05".to_string(), 80),
        Bay::Blocked { from: 22, to: 6 },
    ];
    for b in &bays {
        println!("{}", describe(b));
    }
}
