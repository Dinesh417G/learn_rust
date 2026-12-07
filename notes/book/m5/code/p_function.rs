// A function is a switch on the car: press it, it does one job, it may hand something back.
fn open_window(percent: u32) -> String {
    format!("window open {percent}%")
}

fn main() {
    let speed = 40;          // a labelled box that holds 40
    let mut fuel = 30;       // `mut`: this box may change later
    fuel = fuel + 10;
    println!("speed {speed}, fuel {fuel} l");
    let msg = open_window(50); // press the switch with 50, keep what comes back
    println!("{msg}");
}
