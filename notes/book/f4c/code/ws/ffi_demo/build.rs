// 2.4.14: build.rs runs before the crate is compiled. cc compiles the C and links it in.
fn main() {
    cc::Build::new().file("src/crust.c").file("src/greet.c").compile("crust");
}
