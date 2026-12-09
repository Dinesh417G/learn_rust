// 2.0: the iterator toolbox.
fn main() {
    let days = ["Mon", "Tue", "Wed", "Thu", "Fri"];
    let layers = [12, 15, 11, 18, 14];

    let pairs: Vec<String> = days.iter().zip(layers.iter()).map(|(d, l)| format!("{d}:{l}")).collect();
    println!("zip:     {pairs:?}");

    let week: Vec<&str> = days.iter().chain(["Sat", "Sun"].iter()).copied().collect();
    println!("chain:   {week:?}");

    let total = layers.iter().fold(0, |acc, l| acc + l);
    println!("fold:    {total} layers");

    let most = layers.iter().copied().reduce(|a, b| a.max(b));
    println!("reduce:  {most:?}");

    println!("sum {} min {:?} max {:?} count {}", layers.iter().sum::<i32>(), layers.iter().min(),
        layers.iter().max(), layers.iter().count());

    let rest: Vec<&&str> = days.iter().skip(2).collect();
    println!("skip(2): {rest:?}");
    println!("nth(3):  {:?}", days.iter().nth(3));
    let every_other: Vec<&&str> = days.iter().step_by(2).collect();
    println!("step_by: {every_other:?}");
}
