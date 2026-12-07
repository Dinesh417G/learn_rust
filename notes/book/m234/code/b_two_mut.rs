// Two people with permission to change at the same time: refused.
fn main() {
    let mut car = String::from("TN02");
    let a = &mut car;
    let b = &mut car;
    a.push_str(" red");
    b.push_str(" blue");
    println!("{car}");
}
