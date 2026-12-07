fn main() {
    let bunnies = 2;               // type worked out: i32
    let carrots: i32 = 4;          // type written: colon, then the type
    let (cars, trucks) = (8, 50);  // a tuple pattern fills two boxes at once
    println!("{bunnies} {carrots} {cars} {trucks}");
}
