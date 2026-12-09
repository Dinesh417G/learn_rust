// corner: printing the protocol struct before it derives Debug (he forgot it in the video)
struct OurData {
    number: u16,
    tag: String,
}

fn main() {
    let a = OurData { number: 12, tag: "Hello World".to_string() };
    println!("{a:?}");
}
