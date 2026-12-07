use std::collections::HashMap;
fn main() {
    // A HashMap: the key cabinet. Key = plate, value = litres in the tank.
    let mut tank: HashMap<&str, u32> = HashMap::new();
    tank.insert("TN01", 40);
    tank.insert("TN02", 300);
    println!("get TN02: {:?}", tank.get("TN02"));
    println!("remove TN01: {:?}", tank.remove("TN01"));
    println!("remove TN09: {:?}", tank.remove("TN09"));
    for litres in tank.values_mut() {    // change every value in place
        *litres += 10;
    }
    for (plate, litres) in &tank {       // walk keys and values
        println!("{plate}: {litres} l");
    }
}
