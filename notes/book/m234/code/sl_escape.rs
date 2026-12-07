// Escape sequences start with a backslash.
fn main() {
    println!("line one\nline two");                 // \n = new line
    println!("Arun said \"brake!\"");                // \" = a quote inside
    println!("folder C:\\garage\\cars");             // \\ = one backslash
    println!("car: \u{1F697}  sunflower: \u{1F33B}"); // \u{..} = a Unicode code point
}
