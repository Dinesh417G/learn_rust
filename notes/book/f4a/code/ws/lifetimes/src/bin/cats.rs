// 2.4.6: a struct that keeps a reference needs a lifetime: CatFeeder<'a>.
struct Cat(String);

impl Cat {
    fn feed(&mut self) {
        self.0 = format!("{} (purring)", self.0);
    }
}

struct CatFeeder<'a> {
    cat: &'a mut Cat,
}

impl<'a> CatFeeder<'a> {
    fn feed(&mut self) {
        self.cat.feed();
    }
}

fn main() {
    let mut cats = vec![Cat("Frodo".to_string()), Cat("Bilbo".to_string())];

    let mut feeders = Vec::new();
    for cat in cats.iter_mut() {
        feeders.push(CatFeeder { cat });
    }

    for feeder in feeders.iter_mut() {
        feeder.feed();
    }

    for cat in cats.iter() {
        println!("{}", cat.0);
    }
}
