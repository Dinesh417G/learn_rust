fn main() {
    let car = String::from("swift");
    let truck = "tata".to_string();
    let bus = "volvo".to_owned();
    let bike: String = "pulsar".into();

    let mut depot = vec![car, truck, bus, bike];  // 1: vec! puts them all in at once
    println!("{:?}", depot);
    println!("depot has {} vehicles", depot.len()); // 2: len
    println!("Who is in bay 1? {}", depot[1]);      // 3: truck moved in: ask the depot
    depot.sort();                                   // 4: sort needs mut
    println!("Sorted: {depot:?}");
    for v in depot {                                // 5: the loop uses up the depot
        println!("checking {v}");
    }
}
