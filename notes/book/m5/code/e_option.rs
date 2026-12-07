// Option<T>: the glovebox. Some(thing) or None. T = any type.
fn main() {
    let spare: Option<&str> = Some("TN09");   // a spare key is inside
    let lost: Option<&str> = None;            // the glovebox is empty
    let litres = Some(40);                    // type worked out: Option<i32>

    if let Some(plate) = spare {              // only if it matches Some
        println!("spare key for {plate}");
    }
    if let Some(plate) = lost {
        println!("never printed {plate}");
    }
    println!("spare is_some {}, lost is_none {}", spare.is_some(), lost.is_none());
    for l in litres {                         // like a Vec of 0 or 1 items
        println!("tank has {l} l");
    }
    for l in lost {
        println!("never printed {l}");
    }
}
