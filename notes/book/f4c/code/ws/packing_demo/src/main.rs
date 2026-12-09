// 2.4.12: how big is a struct really? The compiler pads it to keep fields aligned.
#![allow(dead_code)] // the fields are only measured here
use std::mem::size_of;

struct OneByte {
    a: u8,
}

struct TwoBytes {
    a: u16,
}

struct ThreeBytes {
    a: u16,
    b: u8,
}

struct FourBytes {
    a: u32,
}

#[repr(packed)]
struct ThreeBytesPacked {
    a: u16,
    b: u8,
}

fn main() {
    println!("OneByte          {}", size_of::<OneByte>());
    println!("TwoBytes         {}", size_of::<TwoBytes>());
    println!("ThreeBytes       {}", size_of::<ThreeBytes>());
    println!("FourBytes        {}", size_of::<FourBytes>());
    println!("ThreeBytesPacked {}", size_of::<ThreeBytesPacked>());
}
