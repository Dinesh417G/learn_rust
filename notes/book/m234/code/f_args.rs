fn fuel_needed(km: u32, km_per_litre: u32) -> u32 {
    km / km_per_litre
}
fn main() {
    println!("{}", fuel_needed(120));
}
