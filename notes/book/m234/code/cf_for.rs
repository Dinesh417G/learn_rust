fn main() {
    let bays = ["TN01", "TN02", "TN03"];
    for plate in bays.iter() {                       // any iterable thing
        println!("{plate}");
    }
    for (bay, plate) in bays.iter().enumerate() {    // a pattern unpacks each item
        println!("bay {bay}: {plate}");
    }
    let end_out: Vec<i32> = (0..4).collect();        // start in, end OUT
    let end_in: Vec<i32> = (0..=4).collect();       // ..= : end in too
    println!("0..4 = {:?}   0..=4 = {:?}", end_out, end_in);
}
