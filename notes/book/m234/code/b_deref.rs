// * goes from the reference down to the value. Only the dot does it for you.
fn add_km(km: &mut i32) {
    *km += 50;                       // without * : compiler error
}

fn wash(s: &mut String) {
    (*s).insert_str(0, "Washed ");   // same as s.insert_str(..)
}

fn main() {
    let mut odo = 1200;
    let mut car = String::from("TN02");
    add_km(&mut odo);
    wash(&mut car);
    println!("{car} has {odo} km");
}
