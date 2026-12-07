use std::mem::size_of;
fn main() {
    println!("u8 {} byte, u16 {}, u32 {}, u64 {}, u128 {}", size_of::<u8>(), size_of::<u16>(),
             size_of::<u32>(), size_of::<u64>(), size_of::<u128>());
    println!("usize on this PC: {} bytes (the size of an address)", size_of::<usize>());
    println!("u8 runs {}..={}, i8 runs {}..={}", u8::MIN, u8::MAX, i8::MIN, i8::MAX);

    let plain = 7;                       // no type written: i32
    let dec = 98_222;                    // underscores are ignored
    let hex = 0xff;
    let oct = 0o77;
    let bin = 0b1111_0000;
    let byte = b'A';                     // one u8 from an ASCII character
    println!("{plain} {dec} {hex} {oct} {bin} {byte}");
    let odd = 1_0_0_0__;                 // legal, just ugly
    println!("{odd}");
}
