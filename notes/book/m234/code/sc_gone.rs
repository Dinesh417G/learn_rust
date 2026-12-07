fn main() {
    let x = 5;
    {
        let y = 99;
        println!("{x}, {y}");
    }
    println!("{x}, {y}");
}
