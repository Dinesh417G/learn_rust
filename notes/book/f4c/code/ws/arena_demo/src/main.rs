// 2.4.11: a bump arena (bumpalo): one block up front, everything allocated inside it, freed all at once.
use bumpalo::Bump;
use bumpalo::collections::{String as BumpString, Vec as BumpVec};

fn main() {
    let arena = Bump::new();
    arena.set_allocation_limit(Some(8 * 1024)); // 8K, as for a small embedded board

    let x = arena.alloc(42u64);
    let name = BumpString::from_str_in("laser", &arena); // needs the "collections" feature
    let mut layers = BumpVec::new_in(&arena);
    for n in 1..=5 {
        layers.push(n);
    }
    println!("x = {x}, name = {name}, layers = {layers:?}");
    println!("arena holds {} bytes", arena.allocated_bytes());

    // ask for more than the limit allows
    match arena.try_alloc_slice_fill_copy(10_000, 0u8) {
        Ok(_) => println!("10,000 bytes more: ok"),
        Err(e) => println!("10,000 bytes more: refused ({e})"),
    }
}
