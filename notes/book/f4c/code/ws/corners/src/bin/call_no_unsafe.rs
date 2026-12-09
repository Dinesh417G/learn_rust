// corner: calling a C function without an unsafe block
unsafe extern "C" {
    fn double_it(x: i32) -> i32;
}

fn main() {
    println!("{}", double_it(21));
}
