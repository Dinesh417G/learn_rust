// 1.10 Length = items stored. Capacity = room reserved. Watch the room double.
fn main() {
    let mut names: Vec<i32> = Vec::new();
    println!("new:       len {:2}  capacity {:2}", names.len(), names.capacity());
    let mut last = names.capacity();
    for i in 1..=33 {
        names.push(i);
        if names.capacity() != last {
            println!("push #{i:<2}  len {:2}  capacity {:2}", names.len(), names.capacity());
            last = names.capacity();
        }
    }
    names.shrink_to_fit();
    println!("shrink:    len {:2}  capacity {:2}", names.len(), names.capacity());
    let ready: Vec<i32> = Vec::with_capacity(33);
    println!("with_capacity(33): len {}  capacity {}", ready.len(), ready.capacity());
}
