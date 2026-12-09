// 2.4.2: get() asks first. It hands back Some(value) or None, never a crash.
fn main() {
    let my_vec = vec![1, 2, 3, 4, 5];
    println!("get(2)  = {:?}", my_vec.get(2));
    println!("get(20) = {:?}", my_vec.get(20));
    if let Some(value) = my_vec.get(2) {
        println!("slot 2 holds {value}");
    }
}
