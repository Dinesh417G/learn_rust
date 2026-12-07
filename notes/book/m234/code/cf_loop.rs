fn main() {
    let mut laps = 0;
    loop {                               // unconditional: runs until break
        laps += 1;
        if laps == 3 { break; }
    }
    println!("laps {laps}");

    'bob: loop {                         // a label: apostrophe + name
        loop {
            println!("inner");
            break 'bob;                  // breaks out of the OUTER loop
        }
    }
    println!("out of both");

    for row in 0..3 {
        if row == 1 { continue; }        // skip to the next round
        println!("row {row}");
    }

    let mut fuel = 3;
    while fuel > 0 {                     // stops when the condition is false
        println!("fuel {fuel}");
        fuel -= 1;
    }

    loop {                               // "do while": the check at the bottom
        println!("runs at least once");
        if fuel == 0 { break; }
    }
}
