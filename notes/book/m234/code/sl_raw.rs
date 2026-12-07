// Raw strings: r"..." does not read escape sequences.
fn main() {
    println!(r"C:\garage\new");                       // backslashes stay as typed
    println!(r#"sign says "No horn""#);               // # lets a quote sit inside
    println!(r###"a raw string looks like r#"..."#"###); // more # to wrap one with #
}
