// corner: a type that cannot become a String
fn just_print_it<T: ToString>(x: T) {
    println!("{}", x.to_string());
}

struct Rhino;

fn main() {
    just_print_it(Rhino);
}
