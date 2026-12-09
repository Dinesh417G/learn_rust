// Lesson 2.7: adapters alone do nothing. No consumer at the end of the chain.
fn main() {
    let v = vec![6, 7, 8];
    v.iter().map(|x| {
        println!("map saw {}", x);
        x * 3
    });
    println!("end of main");
}
