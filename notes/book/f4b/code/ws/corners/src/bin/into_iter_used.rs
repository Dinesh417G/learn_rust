// corner: the Vec after into_iter
fn main() {
    let w = vec![7, 8, 9];
    for n in w.into_iter() {
        print!("{n} ");
    }
    println!("{w:?}");
}
