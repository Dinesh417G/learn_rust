// 2.5: floats are approximations.
use rust_decimal::Decimal;

fn main() {
    println!("--- small sums ---");
    println!("f64 0.01 + 0.02     = {}", 0.01_f64 + 0.02);
    println!("f32 0.01 + 0.02     = {}", 0.01_f32 + 0.02);
    println!("f64 0.1 + 0.2       = {}", 0.1_f64 + 0.2);
    println!("f64 0.001 + 0.002   = {}", 0.001_f64 + 0.002);
    println!("f64 0.0001 + 0.0002 = {}", 0.0001_f64 + 0.0002);
    println!("f64 199.7 + 1.0     = {}", 199.7_f64 + 1.0);
    println!("f32 199.7 + 1.0     = {}", 199.7_f32 + 1.0);
    println!("0.1 + 0.2 == 0.3 ?    {}", 0.1_f64 + 0.2 == 0.3);
    println!("|diff| < 1e-9 ?       {}", ((0.1_f64 + 0.2) - 0.3).abs() < 1e-9);

    println!("--- money: one paisa added a million times ---");
    let mut f32_rupees = 0.0_f32;
    let mut f64_rupees = 0.0_f64;
    let mut dec_rupees = Decimal::ZERO;
    let paisa = Decimal::new(1, 2); // 0.01
    for _ in 0..1_000_000 {
        f32_rupees += 0.01;
        f64_rupees += 0.01;
        dec_rupees += paisa;
    }
    println!("f32     {f32_rupees}");
    println!("f64     {f64_rupees}");
    println!("Decimal {dec_rupees}");

    println!("--- the build plate: 5000 layers of 0.04 mm ---");
    let mut z32 = 0.0_f32;
    let mut z64 = 0.0_f64;
    let mut z_um: i64 = 0;
    for _ in 0..5000 {
        z32 += 0.04;
        z64 += 0.04;
        z_um += 40;
    }
    println!("f32 {z32} mm");
    println!("f64 {z64} mm");
    println!("i64 {z_um} um = {}.{:03} mm", z_um / 1000, z_um % 1000);
    println!("f64 == 200.0 ? {}", z64 == 200.0);
}
