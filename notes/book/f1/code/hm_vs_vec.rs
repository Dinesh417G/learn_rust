// Needle in a haystack: find the last of 200,000 users in a Vec and in a HashMap.
use std::collections::HashMap;
use std::time::Instant;

fn main() {
    let n = 200_000;
    let target = format!("user{}", n - 1);

    let t = Instant::now();
    let vec: Vec<String> = (0..n).map(|i| format!("user{i}")).collect();
    let vec_insert = t.elapsed();

    let t = Instant::now();
    let mut map: HashMap<String, usize> = HashMap::new();
    for i in 0..n {
        map.insert(format!("user{i}"), i);
    }
    let map_insert = t.elapsed();

    let t = Instant::now();
    let mut looked = 0;
    let found = vec.iter().find(|u| { looked += 1; **u == target });
    let vec_find = t.elapsed();

    let t = Instant::now();
    let got = map.get(&target);
    let map_get = t.elapsed();

    println!("insert {n}: Vec {:>8} us   HashMap {:>8} us", vec_insert.as_micros(), map_insert.as_micros());
    println!("find last: Vec looked at {looked} names, {} us -> {:?}", vec_find.as_micros(), found.is_some());
    println!("get  last: HashMap hashed once, {} us -> {:?}", map_get.as_micros(), got.is_some());
}
