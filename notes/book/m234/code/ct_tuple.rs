fn main() {
    // A tuple: values of DIFFERENT types, side by side, no names.
    let info: (u8, f64, i32) = (1, 3.3, 999);
    let plate_speed = ("TN01", 80);
    println!("first {}, second {}", info.0, info.1);   // dot + position, from 0
    let (plate, speed) = plate_speed;                  // or unpack all at once
    println!("{plate} at {speed} km/h");
}
