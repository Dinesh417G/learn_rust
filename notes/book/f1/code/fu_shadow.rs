// mut changes the box; shadowing makes a new box with the same name.
fn main() {
    let mut fuel = 5;
    fuel += 1;                     // changed in place
    println!("mut: {fuel}");

    let km = 5;
    let km = km + 1;               // a NEW km hides the old one
    println!("shadow: {km}");
}
