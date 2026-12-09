// 1.1: perfectly good code, as the video says. Clippy still has advice.
fn main() {
    let numbers: Vec<i32> = (0..100).collect();
    for i in 0..numbers.len() {
        println!("{}", numbers[i]);
    }
}

fn ignore_me() {}
