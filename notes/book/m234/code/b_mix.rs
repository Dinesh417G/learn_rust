// A reader and a changer at the same time: refused too.
fn main() {
    let mut car = String::from("TN02");
    let reader = &car;
    let changer = &mut car;
    changer.push_str(" red");
    println!("{reader}");
}
