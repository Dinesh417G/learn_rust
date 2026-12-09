// 2.4.13: our own tiny protocol: u16 little-endian, then the string's length as u64, then its bytes.
use std::fs::File;
use std::io::Write;

#[derive(Debug)]
struct OurData {
    number: u16,
    tag: String,
}

fn main() {
    let a = OurData { number: 12, tag: "Hello World".to_string() };

    // write it
    let mut file = File::create("bytes.bin").unwrap();
    let written = file.write(&a.number.to_le_bytes()).unwrap();
    assert_eq!(written, 2);
    let len = a.tag.len() as u64;
    let written = file.write(&len.to_le_bytes()).unwrap();
    assert_eq!(written, 8);
    let written = file.write(a.tag.as_bytes()).unwrap();
    assert_eq!(written, a.tag.len());
    drop(file);

    // read it back
    let bytes = std::fs::read("bytes.bin").unwrap();
    println!("bytes.bin is {} bytes: {:?}", bytes.len(), bytes);
    let number = u16::from_le_bytes(bytes[0..2].try_into().unwrap());
    let length = u64::from_le_bytes(bytes[2..10].try_into().unwrap());
    let tag = std::str::from_utf8(&bytes[10..(10 + length as usize)]).unwrap();
    let back = OurData { number, tag: tag.to_string() };
    println!("{back:?}");

    // note: the same number in the other byte orders
    println!("12 little-endian {:?}, big-endian {:?}, native {:?}", 12u16.to_le_bytes(), 12u16.to_be_bytes(), 12u16.to_ne_bytes());
    println!("as JSON it would be {} bytes", r#"{"number":12,"tag":"Hello World"}"#.len());
}
