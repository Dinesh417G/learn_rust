// Lesson 2.7: the three flavours, their short forms, other iterators and drain.
use std::collections::HashMap;

fn main() {
    let mut v = vec![6, 7, 8];

    for x in v.iter() {
        print!("{} ", x); // x is &i32: only looking
    }
    println!("<- iter(), v still has {} items", v.len());

    for x in v.iter_mut() {
        *x *= 10; // x is &mut i32: change in place
    }
    println!("after iter_mut(): {:?}", v);

    for x in &v {
        print!("{} ", x); // short form of v.iter()
    }
    println!("<- for x in &v");

    for x in &mut v {
        *x += 1; // short form of v.iter_mut()
    }
    println!("after for x in &mut v: {:?}", v);

    let mut parts = HashMap::new();
    parts.insert("bolt", 40);
    parts.insert("nut", 25);
    let mut keys: Vec<_> = parts.keys().collect();
    keys.sort();
    let mut values: Vec<_> = parts.values().collect();
    values.sort();
    println!("keys {:?} values {:?}", keys, values);

    let drained: Vec<i32> = v.drain(..).collect();
    println!("drained {:?}, v is now {:?} and can still be used", drained, v);
    v.push(1);
    println!("v after push: {:?}", v);

    let mut pairs: Vec<_> = parts.drain().collect();
    pairs.sort();
    println!("HashMap drain gave {:?}, map now has {} entries", pairs, parts.len());
}
