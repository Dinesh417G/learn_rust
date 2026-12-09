// 2.4.12 (note): Rust may reorder fields; repr(C) keeps the order you wrote, like C does.
#![allow(dead_code)]
use std::mem::{offset_of, size_of};

struct RustOrder {
    a: u8,
    b: u32,
    c: u8,
}

#[repr(C)]
struct COrder {
    a: u8,
    b: u32,
    c: u8,
}

fn main() {
    println!("Rust order: size {:2}, a at {}, b at {}, c at {}", size_of::<RustOrder>(),
             offset_of!(RustOrder, a), offset_of!(RustOrder, b), offset_of!(RustOrder, c));
    println!("repr(C):    size {:2}, a at {}, b at {}, c at {}", size_of::<COrder>(),
             offset_of!(COrder, a), offset_of!(COrder, b), offset_of!(COrder, c));
}
