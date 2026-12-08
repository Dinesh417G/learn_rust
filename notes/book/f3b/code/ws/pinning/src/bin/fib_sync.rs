// 3.12: plain recursion, nothing async: each call waits on the call stack.
fn fibonacci(n: u32) -> u32 {
    match n {
        0 => 0,
        1 => 1,
        _ => fibonacci(n - 1) + fibonacci(n - 2),
    }
}

fn main() {
    println!("fibonacci(10) = {}", fibonacci(10));
}
