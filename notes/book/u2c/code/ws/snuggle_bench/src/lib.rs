//! Nathan's three versions of `snuggle` from lesson 2.17, side by side, so one benchmark run can
//! compare them.

/// The typical, multiplication approach
pub fn snuggle_multiply(bunnies: u128) -> u128 {
    bunnies * 8
}

/// The loop approach
pub fn snuggle_loop(bunnies: u128) -> u128 {
    let mut result = 0;
    for _ in 0..8 {
        result += bunnies
    }
    result
}

/// The bit-shift approach
pub fn snuggle_shift(bunnies: u128) -> u128 {
    bunnies << 3
}
