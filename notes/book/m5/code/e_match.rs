fn main() {
    // match = the CASE selector. Arms are checked top to bottom; _ = everything else.
    for gear in [0, 1, 2, 5] {
        let word = match gear {
            0 => "neutral",
            1 | 2 => "slow",
            _ => "fast",
        };                                   // value used in let: semicolon after }
        println!("gear {gear} is {word}");
    }
    let gear = 1;
    match gear {                             // value not used: arms give () (unit)
        0 => println!("parked"),
        _ => println!("moving"),
    }
}
