// corner: a reference to a field of a packed struct
#[repr(packed)]
struct ThreeBytesPacked {
    a: u16,
    b: u8,
}

fn main() {
    let t = ThreeBytesPacked { a: 1, b: 2 };
    let r = &t.a;
    println!("{r} {}", t.b);
}
