// async fn in a trait, then a box of "any advertisement"
trait Advertisement {
    async fn run(&self);
}

struct Modal;

impl Advertisement for Modal {
    async fn run(&self) {}
}

fn main() {
    let ads: Vec<Box<dyn Advertisement>> = vec![Box::new(Modal)];
}
