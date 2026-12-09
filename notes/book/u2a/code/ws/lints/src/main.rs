// The four kinds of Clippy warning from lesson 2.1, one small function each.

// 1. Style: works, but not idiomatic.
fn double(x: i32) -> i32 {
    return x * 2;
}

// 2. Correctness: compiles, but is wrong or useless.
fn same_as_itself(x: i32) -> bool {
    x == x
}

// 3a. Complexity, for sure: extra parentheses.
fn next(x: i32) -> i32 {
    double((x + 1))
}

// 3b. Complexity, a guess: more than seven arguments.
fn mix(a: i32, b: i32, c: i32, d: i32, e: i32, f: i32, g: i32, h: i32) -> i32 {
    a + b + c + d + e + f + g + h
}

// 3c. The same function, the guess switched off with an outer attribute.
#[allow(clippy::too_many_arguments)]
fn mix_allowed(a: i32, b: i32, c: i32, d: i32, e: i32, f: i32, g: i32, h: i32) -> i32 {
    a + b + c + d + e + f + g + h
}

// 4. Performance: clone everything into a new Vec only to count it.
fn how_many(v: &[i32]) -> usize {
    v.iter().cloned().collect::<Vec<i32>>().len()
}

fn main() {
    let v = vec![6, 7, 8];
    println!("{} {} {}", double(21), same_as_itself(5), next(1));
    println!("{} {}", mix(1, 2, 3, 4, 5, 6, 7, 8), mix_allowed(1, 2, 3, 4, 5, 6, 7, 8));
    println!("{}", how_many(&v));
}
