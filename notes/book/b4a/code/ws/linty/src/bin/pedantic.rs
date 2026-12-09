// 1.1: the cranky older programmer, switched on for this whole file.
#![warn(clippy::pedantic)]

fn average(numbers: Vec<i32>) -> f64 {
    let sum: i32 = numbers.iter().sum();
    sum as f64 / numbers.len() as f64
}

fn main() {
    let numbers: Vec<i32> = (0..100).collect();
    println!("average {}", average(numbers));
}
