// Three ways in: bytes, chars (scalars), and nth instead of [ ].
fn main() {
    let plate = "TN02";
    let b = plate.as_bytes();                 // the raw UTF-8 bytes: indexable
    println!("bytes {:?}", b);
    println!("b[0] = {} = '{}'", b[0], b[0] as char);

    let town = "சென்னை";                       // Chennai, in Tamil
    println!("{town}: {} bytes, {} chars", town.len(), town.chars().count());
    for c in town.chars() {
        print!("[{c}] ");
    }
    println!();
    println!("nth(1) = {:?}", town.chars().nth(1));
}
