// corner (edition 2024): an unsafe fn still wants an unsafe block around the unsafe call
unsafe fn third(v: &[i32]) -> i32 {
    *v.get_unchecked(2)
}

fn main() {
    let my_vec = vec![1, 2, 3, 4, 5];
    println!("{}", unsafe { third(&my_vec) });
}
