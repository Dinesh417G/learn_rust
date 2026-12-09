// corner: no_mangle written the old way, in edition 2024
#[no_mangle]
pub extern "C" fn hello_from_rust() {
    println!("hello");
}

fn main() {
    hello_from_rust();
}
