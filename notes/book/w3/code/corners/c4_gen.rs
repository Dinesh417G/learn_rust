// "The generator syntax has been in nightly Rust for quite a while": a gen block on stable
fn main() {
    let numbers = gen {
        yield 1;
        yield 2;
    };
}
