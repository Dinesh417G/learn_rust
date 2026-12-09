// Yes, yes, we know. It's an exercise, compiler, we want it that way!
#[allow(unused_mut)]

fn main() {
    // 1. A closure that returns the square of an integer.
    let square = |x| x * x;
    println!("5 squared is {}", square(5));

    // 2. map with a closure over a tuple: first + 1, second left alone (tuple indexing).
    let pairs = vec![(0, 1), (2, 3), (4, 5)];
    pairs
        .into_iter()
        .map(|t| (t.0 + 1, t.1))
        .for_each(|t| println!("{:?}", t));

    // 2, the other way: destructure the tuple in the parameter list.
    let pairs = vec![(0, 1), (2, 3), (4, 5)];
    pairs
        .into_iter()
        .map(|(x, y)| (x + 1, y))
        .for_each(|t| println!("{:?}", t));

    // 3. iter_mut, then the short form &mut.
    let mut numbers = vec![1, 2, 3, 4];
    for x in numbers.iter_mut() {
        *x *= 3;
    }
    println!("{:?}", numbers); // should print [3, 6, 9, 12]
    let mut numbers = vec![1, 2, 3, 4];
    for x in &mut numbers {
        *x *= 3;
    }
    println!("{:?}", numbers);

    // 4. into_iter, filter out words with an "h", upper-case the rest, collect.
    let words = vec!["autobot", "beach", "car", "decepticon", "energon", "frothy"];
    let transformed = words
        .into_iter()
        .filter(|s| !s.contains("h"))
        .map(|w| w.to_uppercase())
        .collect::<Vec<_>>();
    println!("Transformed: {:?}", transformed);
}
