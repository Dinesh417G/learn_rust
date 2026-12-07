fn add_km(km: &mut i32) {
    km += 50;
}

fn main() {
    let mut odo = 1200;
    add_km(&mut odo);
    println!("{odo}");
}
