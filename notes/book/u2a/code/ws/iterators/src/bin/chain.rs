// Lesson 2.7: the for loop, the same thing in functional style, adapters and consumers.
fn main() {
    let v = vec![6, 7, 8];
    for num in v {
        println!("for loop: {}", num);
    }
    // `v` is gone here: the for loop called into_iter() and consumed it.

    let v = vec![6, 7, 8];
    v.into_iter().for_each(|num| println!("for_each: {}", num));

    let v = vec![6, 7, 8];
    v.into_iter()
        .map(|x: i32| x * 3) // 6, 7, 8 -> 18, 21, 24 (map takes ownership)
        .filter(|y: &i32| *y % 2 == 0) // keep the even ones (filter gets a reference)
        .for_each(|z| println!("kept: {}", z));

    let v = vec![6, 7, 8];
    let total: i32 = v.into_iter().map(|x| x * 3).filter(|y| y % 2 == 0).sum();
    println!("sum with an annotated variable: {}", total);

    let v = vec![6, 7, 8];
    println!("sum with the turbofish: {}", v.into_iter().map(|x| x * 3).filter(|y| y % 2 == 0).sum::<i32>());

    let v = vec![6, 7, 8];
    let all: Vec<_> = v.into_iter().map(|x| x * 3).collect();
    println!("collect into Vec<_>: {:?}", all);

    let v = vec![6, 7, 8];
    let again = v.into_iter().map(|x| x * 3).collect::<Vec<_>>();
    println!("collect with the turbofish: {:?}", again);
}
