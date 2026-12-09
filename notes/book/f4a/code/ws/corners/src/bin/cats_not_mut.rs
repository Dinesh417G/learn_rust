// corner: iter_mut on a list that is not mut
struct Cat(String);

fn main() {
    let cats = vec![Cat("Frodo".to_string())];
    for cat in cats.iter_mut() {
        cat.0.push_str("!");
    }
}
