// corner: the cat lives in an inner scope, the feeder outside it
struct Cat(String);

struct CatFeeder<'a> {
    cat: &'a Cat,
}

fn main() {
    let feeder;
    {
        let cat = Cat("Frodo".to_string());
        feeder = CatFeeder { cat: &cat };
    }
    println!("{}", feeder.cat.0);
}
