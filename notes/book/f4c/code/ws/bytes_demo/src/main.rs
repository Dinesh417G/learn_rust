// 2.4.13: bytemuck: treat a slice of plain data as bytes, write it to disk, read it back as data.
use bytemuck::{Pod, Zeroable};

#[repr(C)] // fixed field order, no surprises (Book 12, chapter 2)
#[derive(Clone, Copy, Debug)]
struct OurData {
    number: u16,
    tag: [u8; 8],
}

// What #[derive(Zeroable, Pod)] would write (the derive also checks there is no padding).
// SAFETY: all fields are plain numbers, any bit pattern is valid, u16 + [u8; 8] = 10 bytes with no padding.
unsafe impl Zeroable for OurData {}
unsafe impl Pod for OurData {}

fn tag(s: &[u8]) -> [u8; 8] {
    let mut t = [0u8; 8];
    t[..s.len()].copy_from_slice(s);
    t
}

fn main() {
    let some_data = vec![
        OurData { number: 1, tag: tag(b"hello") },
        OurData { number: 2, tag: tag(b"world") },
    ];

    let bytes: &[u8] = bytemuck::cast_slice(&some_data); // no copy: the same memory, seen as bytes
    std::fs::write("data.bin", bytes).unwrap();
    println!("wrote {} bytes: {:?}", bytes.len(), bytes);

    let bytes = std::fs::read("data.bin").unwrap();
    let back: &[OurData] = bytemuck::cast_slice(&bytes);
    println!("{back:?}");
    println!("tag 1 as text: {}", String::from_utf8_lossy(&back[0].tag).trim_end_matches('\0'));
}
