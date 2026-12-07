// ▶ 1.5.7 Enums, retold as a vehicle depot (2026-12-07). Numbers = the video's order.
use std::fs::File;

// 1-2. An enum = ONE of these, never two at once. A variant may carry data.
//      (video: DispenserItem Empty / Ammo(u8) / Things(String, i32) / Place { x, y })
enum Bay {
    Empty,                       // no data
    Parked(String),              // one value: the plate
    Charging(String, u32),       // a tuple: plate + percent
    Blocked { from: u32, to: u32 }, // an anonymous struct: closed hours
}

fn describe(b: &Bay) -> String {
    // 5. match = CASE in ST: every variant needs an arm; arms run top to bottom.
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

    // 3. Option<T> = maybe a value: Some(x) or None. Rust's answer to null.
    let spare: Option<&str> = Some("TN09");
    let lost: Option<&str> = None;
    // 4. if let = check ONE variant and unpack it.
    if let Some(plate) = spare {
        println!("spare key for {plate}");
    }
    println!("lost is_none: {}", lost.is_none());

    // 5. match with _ = the catch-all, always last. A match gives a value (note the ;).
    let gear = 3;
    let word = match gear {
        0 => "neutral",
        1 | 2 => "slow",
        _ => "fast",
    };
    println!("gear {gear} is {word}");

    // 6. Result<T, E> = worked (Ok) or failed (Err). No exceptions in Rust.
    match File::open("logbook.txt") {
        Ok(_) => println!("logbook open"),
        Err(e) => println!("no logbook: {e}"),
    }
    let r: Result<u32, String> = Err("tank sensor dead".to_string());
    println!("is_ok {}  is_err {}", r.is_ok(), r.is_err());
    // .unwrap() / .expect("msg") take the Ok value or CRASH the program: your choice.
}
