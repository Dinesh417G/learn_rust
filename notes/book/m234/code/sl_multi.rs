// A string can span lines. Three ways to write the same shopping list.
fn main() {
    let raw_lines = "spares:
        tyre
        horn";
    println!("1) {raw_lines}");

    let joined = "spares: \
        tyre \
        horn";
    println!("2) {joined}");

    let clean = "spares:\n\
        tyre\n\
        horn";
    println!("3) {clean}");
}
