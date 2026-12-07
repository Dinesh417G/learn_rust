// 1: is_some + unwrap.  2: inspect with if let.
fn inspect(bay: Option<&str>) {
    if let Some(plate) = bay {
        println!("You passed in {plate}");
    }                               // None: does nothing
}
fn main() {
    let spare: Option<&str> = Some("TN09");
    if spare.is_some() {
        let plate = spare.unwrap();
        println!("{plate}");
    }
    inspect(None);
    inspect(Some("TN05"));
}
