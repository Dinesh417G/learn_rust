// not in the video: what a panic looks like with panic = "unwind" (the default) and with panic = "abort".
struct Laser;

impl Drop for Laser {
    fn drop(&mut self) {
        println!("Drop: laser off"); // cleanup that only runs while unwinding
    }
}

fn main() {
    let _laser = Laser;
    println!("laser on");
    let readings: Vec<u32> = Vec::new();
    println!("{}", readings[3]); // index 3 of an empty Vec: panic
}
