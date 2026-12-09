// 2.4.2: get_unchecked skips the check. Only allowed inside unsafe.
fn main() {
    let mut my_vec = vec![1, 2, 3, 4, 5];
    unsafe {
        let value = my_vec.get_unchecked(2);
        println!("get_unchecked(2) = {value}");
        *my_vec.get_unchecked_mut(2) = 30;
    }
    println!("my_vec = {my_vec:?}");
}
