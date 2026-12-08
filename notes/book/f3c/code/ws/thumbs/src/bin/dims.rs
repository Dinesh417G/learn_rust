// Prints the pixel size and file size of each picture named on the command line.
fn main() {
    for path in std::env::args().skip(1) {
        let (w, h) = image::image_dimensions(&path).unwrap();
        let bytes = std::fs::metadata(&path).unwrap().len();
        println!("{path}: {w} x {h}, {bytes} bytes");
    }
}
