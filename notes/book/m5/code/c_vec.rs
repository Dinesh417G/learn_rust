fn main() {
    // A Vec: one row of bays, one kind of thing in it.
    let mut row: Vec<&str> = Vec::new();
    row.push("TN01");                    // in at the end
    row.push("TN02");
    row.push("TN03");
    let out = row.pop();                 // out from the end (a stack)
    println!("row {:?}, drove out {:?}", row, out);
    println!("bay 0 holds {}, {} cars", row[0], row.len());

    // vec! : the row written out at once.
    let mut fuel = vec![40, 300, 12, 40];
    fuel.sort();
    println!("sorted {:?}", fuel);
    fuel.insert(1, 25);                  // a few of the many methods
    fuel.remove(0);
    println!("after insert/remove {:?}", fuel);
    println!("binary_search 300: {:?}", fuel.binary_search(&300));
    println!("repeat: {:?}", vec!["cone"].repeat(3));
}
