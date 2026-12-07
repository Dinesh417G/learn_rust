// ▶ 1.5.6 Exercise J - Collections, retold as a depot (2026-12-07).
// Same steps as exercise j_collections: things -> vehicles.

fn main() {
    // Four Strings, four ways to make one (all give the same kind of String).
    let car = String::from("swift");
    let truck = "tata".to_string();
    let bus = "volvo".to_owned();
    let bike: String = "pulsar".into();

    // 1. Park all four in one row: they MOVE into the Vec (the row owns them now).
    let mut depot = vec![car, truck, bus, bike];
    println!("{:?}", depot);

    // 2. How many parked?
    println!("depot has {} vehicles", depot.len());

    // 3. `truck` was moved into the row: ask the row for bay 1 instead.
    println!("Who is in bay 1? {}", depot[1]);

    // 4. Sort the row (needs `mut`: sorting changes the row).
    depot.sort();
    println!("Sorted: {depot:?}");

    // 5. Walk the row; `for v in depot` hands each one out and empties the row.
    for v in depot {
        println!("checking {v}");
    }

    // Challenges (yours, later): a row of 1024 zeroes with vec![...; ...],
    // then a for loop that puts index * 2 in each bay.
}
