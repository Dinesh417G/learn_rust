// ▶ 1.5.5 Collections, retold as a vehicle depot (2026-12-07). Numbers = the video's order.
use std::collections::{BTreeMap, BinaryHeap, HashMap, HashSet, VecDeque};

fn main() {
    // 1. Vec<T> = one parking row, ONE type only (here: plate numbers as &str).
    let mut row: Vec<&str> = Vec::new();
    // 2. push = park at the end of the row, pop = the LAST car drives out (and you get it back).
    row.push("TN01");
    row.push("TN02");
    row.push("TN03");
    let left = row.pop();
    println!("row {:?}, drove out {:?}", row, left);
    // 3. Index = bay number, counted from 0. Check len first: a bay that is not there = panic.
    println!("bay 0 holds {}, row has {} cars", row[0], row.len());
    // 4. vec![...] = park a whole row in one go.
    let mut fuel = vec![40, 300, 12];
    // 5. Lots of ready tools on a Vec: sort, insert, remove, ...
    fuel.sort();
    println!("fuel sorted {:?}", fuel);

    // 6. HashMap<K, V> = the key cabinet: plate -> fuel. Find by key, not by bay number.
    let mut tank: HashMap<&str, u32> = HashMap::new();
    tank.insert("TN01", 40);
    tank.insert("TN02", 300);
    println!("TN02 has {:?} l", tank.get("TN02"));
    println!("removed TN01: {:?}", tank.remove("TN01")); // Some(40): maybe-a-value (Option, video 1.5.7)
    println!("removed TN09: {:?}", tank.remove("TN09")); // None: no such key
    // 7. Walk the cabinet: keys and values together.
    for (plate, litres) in &tank {
        println!("{plate}: {litres} l");
    }

    // 8. The other collections, one line each.
    let mut wash: VecDeque<&str> = VecDeque::new();          // car-wash queue: in at the back,
    wash.push_back("bus");                                     // out at the front
    wash.push_back("car");
    println!("wash first: {:?}", wash.pop_front());
    let mut urgent = BinaryHeap::new();                         // priority: biggest number first
    urgent.push(2); urgent.push(9); urgent.push(5);
    println!("most urgent: {:?}", urgent.pop());
    let banned: HashSet<&str> = ["TN07", "TN07", "KA01"].into_iter().collect(); // no duplicates
    println!("banned plates: {}", banned.len());
    let board: BTreeMap<&str, u32> = [("TN03", 12), ("KA01", 50), ("MH12", 7)].into_iter().collect();
    println!("board sorted: {:?}", board);                     // keys always in order
}
