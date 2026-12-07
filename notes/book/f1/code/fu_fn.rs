// Functions: parameters with types, -> the return type, tail expression or return.
fn double(n: i32) -> i32 {
    n * 2                          // idiomatic: no return, no semicolon
}

fn double_or_nothing(n: i32) -> i32 {
    if n > 0 {
        return n * 2;              // early return: say it out loud
    }
    0
}

fn main() {
    let n = double(5);
    println!("{}", n);             // long form
    println!("{n}");               // short form
    println!("{}", double_or_nothing(5));
    println!("{}", double_or_nothing(-3));

    let i = 5;
    let m = if i == 5 { 6 } else { 0 };   // logic straight inside a let
    println!("{m}");
}
