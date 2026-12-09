// Rust's own benchmark harness: nightly only (`cargo +nightly bench`), as Nathan says.
#![feature(test)]
extern crate test;

use snuggle_bench::{snuggle_loop, snuggle_multiply, snuggle_shift};
use test::{black_box, Bencher};

#[bench]
fn snuggle_2_multiply(b: &mut Bencher) {
    b.iter(|| snuggle_multiply(black_box(2)));
}

#[bench]
fn snuggle_2_loop(b: &mut Bencher) {
    b.iter(|| snuggle_loop(black_box(2)));
}

#[bench]
fn snuggle_2_shift(b: &mut Bencher) {
    b.iter(|| snuggle_shift(black_box(2)));
}
