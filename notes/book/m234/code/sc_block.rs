fn main() {
    let x = 5;                  // x lives from here to the end of main
    {
        let y = 99;             // y lives only inside this inner block
        println!("{x}, {y}");   // x is visible in nested blocks
    }                           // y is dropped HERE, at once
    println!("{x}");
}
