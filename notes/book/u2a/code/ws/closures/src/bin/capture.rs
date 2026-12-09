// Lesson 2.8: closures borrow, move, or take a clone.
fn main() {
    let add = |x, y| x + y;
    println!("add(1, 2) = {}", add(1, 2));

    let nothing = || {};
    nothing();

    let s = "🍓".to_string();
    let f = || println!("borrowing closure: {}", s);
    f();
    f();
    println!("outside, s is still here: {}", s);

    let g = move || println!("move closure owns: {}", s);
    g();
    // println!("{}", s); // would not compile: s moved into g

    let s2 = "🍓".to_string();
    let s2_clone = s2.clone();
    let h = move || println!("move closure with a clone: {}", s2_clone);
    h();
    println!("outside, the original is still here: {}", s2);

    let handle = std::thread::spawn(move || format!("from another thread: {}", s2));
    println!("{}", handle.join().unwrap());
}
