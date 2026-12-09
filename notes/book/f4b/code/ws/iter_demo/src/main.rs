// 2.4.9: four ways to walk a Vec.
fn main() {
    let mut v = vec![1, 2, 3];

    for n in v.iter() {
        print!("{n} "); // look: &i32, the Vec stays
    }
    println!("<- iter");

    for n in v.iter_mut() {
        *n *= 10; // change in place: &mut i32
    }
    println!("{v:?} <- after iter_mut");

    let drained: Vec<i32> = v.drain(..).collect(); // takes them out, the Vec stays usable
    println!("{drained:?} drained, v is now {v:?}, still usable: len {}", v.len());

    let w = vec![7, 8, 9];
    for n in w.into_iter() {
        print!("{n} "); // owns each i32; w is used up
    }
    println!("<- into_iter");
}
