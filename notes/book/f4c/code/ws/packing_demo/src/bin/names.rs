// 2.4.12 (note): what the names look like inside the compiled file. One function mangled, one not.
pub fn say_hello() {
    println!("hello from a mangled name");
}

#[unsafe(no_mangle)] // edition 2024 spells it unsafe(...): you promise the name clashes with nothing
pub extern "C" fn say_hello_c() {
    println!("hello from a kept name");
}

fn main() {
    say_hello();
    say_hello_c();
}
