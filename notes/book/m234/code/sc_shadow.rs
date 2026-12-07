fn main() {
    let x = 5;
    {
        let x = 99;             // a NEW x hides the outer one in this block
        println!("inner x {x}");
    }                           // inner x dropped; outer x visible again
    println!("outer x {x}");

    let mut speed = 40;
    speed += 10;
    let speed = speed;          // same scope: same name, now immutable
    println!("speed {speed}");

    let gear = "3";             // text...
    let gear: u32 = gear.parse().unwrap(); // ...shadowed as a number
    println!("gear + 1 = {}", gear + 1);
}
