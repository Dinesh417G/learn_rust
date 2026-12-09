// corner: the feeder keeps &Cat (not &mut), then tries to feed it
struct Cat(String);

impl Cat {
    fn feed(&mut self) {
        self.0 = format!("{} (purring)", self.0);
    }
}

struct CatFeeder<'a> {
    cat: &'a Cat,
}

impl<'a> CatFeeder<'a> {
    fn feed(&mut self) {
        self.cat.feed();
    }
}

fn main() {
    let cats = vec![Cat("Frodo".to_string())];
    let mut feeders = Vec::new();
    for cat in cats.iter() {
        feeders.push(CatFeeder { cat });
    }
    for f in feeders.iter_mut() {
        f.feed();
    }
}
