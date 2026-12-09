// 2.4.4: Rust already wrote that smart pointer for us: Box.
fn main() {
    let my_num = Box::new(12);
    println!("my_num = {my_num}");
    let v = vec![1, 2, 3];
    println!("vec: len {} capacity {}", v.len(), v.capacity());
}
