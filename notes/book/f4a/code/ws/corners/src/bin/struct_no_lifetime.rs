// corner: a struct that keeps a reference, with no lifetime
struct Cat(String);

struct CatFeeder {
    cat: &mut Cat,
}

fn main() {}
