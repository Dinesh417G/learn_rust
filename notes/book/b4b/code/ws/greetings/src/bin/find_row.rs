// 2.0: find one row, the imperative way and the iterator way, with timings.
use std::time::Instant;

struct Row {
    language: String,
    message: String,
}

fn table() -> Vec<Row> {
    [
        ("English", "Hello"),
        ("French", "Bonjour"),
        ("Spanish", "Hola"),
        ("Russian", "Zdravstvuyte"),
        ("Chinese", "Ni Hao"),
        ("Italian", "Ciao"),
        ("Japanese", "Konnichiwa"),
        ("German", "Hallo"),
        ("Hindi", "Namaste"),
        ("Tamil", "Vanakkam"),
    ]
    .iter()
    .map(|(l, m)| Row { language: l.to_string(), message: m.to_string() })
    .collect()
}

fn main() {
    // Imperative: a for loop with break.
    let now = Instant::now();
    let rows = table();
    for row in rows.iter() {
        if row.language == "French" {
            println!("imperative: {}", row.message);
            break;
        }
    }
    let imperative = now.elapsed();

    // Iterator: filter + for_each.
    let now = Instant::now();
    let rows = table();
    rows.iter()
        .filter(|r| r.language == "French")
        .for_each(|r| println!("filter + for_each: {}", r.message));
    let filtered = now.elapsed();

    // Iterator: find returns an Option.
    let now = Instant::now();
    let rows = table();
    let found = rows.iter().find(|r| r.language == "French");
    if let Some(r) = found {
        println!("find: {}", r.message);
    }
    let find = now.elapsed();

    // Imperative again, now that stdout is warmed up.
    let now = Instant::now();
    let rows = table();
    for row in rows.iter() {
        if row.language == "French" {
            println!("imperative again: {}", row.message);
            break;
        }
    }
    let again = now.elapsed();

    println!("imperative        {:>8} ns", imperative.as_nanos());
    println!("filter + for_each {:>8} ns", filtered.as_nanos());
    println!("find              {:>8} ns", find.as_nanos());
    println!("imperative again  {:>8} ns", again.as_nanos());
}
