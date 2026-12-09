// Lesson 2.8: passing closures to and from functions needs Fn, FnMut or FnOnce from std::ops.
fn apply<F: Fn(i32) -> i32>(f: F, x: i32) -> i32 {
    f(x)
}

fn apply_twice<F: FnMut()>(mut f: F) {
    f();
    f();
}

fn consume<F: FnOnce() -> String>(f: F) -> String {
    f()
}

fn make_adder(n: i32) -> impl Fn(i32) -> i32 {
    move |x| x + n
}

fn main() {
    println!("Fn: {}", apply(|x| x * x, 7));
    let mut count = 0;
    apply_twice(|| count += 1);
    println!("FnMut ran twice, count = {}", count);
    let s = String::from("strawberry");
    println!("FnOnce: {}", consume(move || s));
    let add5 = make_adder(5);
    println!("returned closure: {}", add5(37));
}
