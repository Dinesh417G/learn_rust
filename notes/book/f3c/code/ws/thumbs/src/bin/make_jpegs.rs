// Paints test photos for the upload runs: plain colour bands, saved as JPEG.
use image::{ImageBuffer, Rgb};

fn main() {
    std::fs::create_dir_all("samples").unwrap();
    let jobs = [
        ("red_truck.jpg", 1600, 1200, [200u8, 40, 30]),
        ("yellow_bus.jpg", 1200, 1600, [230, 190, 20]),
        ("blue_car.jpg", 640, 360, [30, 70, 200]),
    ];
    for (name, w, h, rgb) in jobs {
        let img = ImageBuffer::from_fn(w, h, |x, y| {
            let band = ((x / 80 + y / 80) % 2) as u8 * 40;
            Rgb([rgb[0].saturating_sub(band), rgb[1].saturating_sub(band), rgb[2].saturating_sub(band)])
        });
        let path = format!("samples/{name}");
        img.save(&path).unwrap();
        let bytes = std::fs::metadata(&path).unwrap().len();
        println!("{path}: {w} x {h}, {bytes} bytes");
    }
    // One heavy photo: speckled noise packs badly, so the file comes out big.
    let mut seed: u32 = 7;
    let img = ImageBuffer::from_fn(3000, 2000, |_, _| {
        seed = seed.wrapping_mul(1_103_515_245).wrapping_add(12_345);
        let v = (seed >> 16) as u8;
        Rgb([v, v / 2, 255 - v])
    });
    img.save("samples/big_plate.jpg").unwrap();
    let bytes = std::fs::metadata("samples/big_plate.jpg").unwrap().len();
    println!("samples/big_plate.jpg: 3000 x 2000, {bytes} bytes");
}
