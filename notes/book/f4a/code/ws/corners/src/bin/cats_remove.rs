// corner: remove a cat while the feeders still point at the cats
struct Cat(String);

struct CatFeeder<'a> {
    cat: &'a mut Cat,
}

fn main() {
    let mut cats = vec![Cat("Frodo".to_string()), Cat("Bilbo".to_string())];
    let mut feeders = Vec::new();
    for cat in cats.iter_mut() {
        feeders.push(CatFeeder { cat });
    }
    cats.remove(0);
    println!("{}", feeders[0].cat.0);
}
