// 2.4.11: a slab: a Vec of slots with keys. Remove one and its slot stays vacant; the next insert reuses it.
use slab::Slab;

fn main() {
    let mut devices = Slab::with_capacity(4);
    let x = devices.insert("axis X");
    let z = devices.insert("axis Z");
    let laser = devices.insert("laser");
    println!("keys: x {x}, z {z}, laser {laser}");

    devices.remove(z);
    println!("removed z: {} in use, slot {z} vacant", devices.len());

    let recoater = devices.insert("recoater");
    println!("recoater got key {recoater}: the vacant slot, nothing moved");
    println!("x is still {} at key {x}", devices[x]);

    // past the capacity asked for
    devices.insert("plate");
    devices.insert("gas flow");
    println!("{} in use, capacity now {}", devices.len(), devices.capacity());
}
