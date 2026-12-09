//! # Documented
//!
//! This crate serves to demonstrate Rust's documentation system and doesn't do anything useful.
//!
//! ```
//! assert_eq!(documented::example_function(2), 4);
//! ```
#![warn(missing_docs)]

pub mod frobnicator;

/// An example function: prints a message including the value of `n` and returns `n` times two.
///
/// # Arguments
///
/// * `n` - the number to double
///
/// # Returns
///
/// `n` times two.
///
/// # Examples
///
/// ```
/// let four = documented::example_function(2);
/// assert_eq!(four, 4);
/// ```
pub fn example_function(n: i32) -> i32 {
    println!("example_function got {n}");
    n * 2
}

/// Divides `a` by `d`. See also [`example_function`] and the
/// [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/).
///
/// # Panics
///
/// Panics when `d` is zero.
pub fn divide(a: i32, d: i32) -> i32 {
    a / d
}

/// Reads an `i32` through a raw pointer.
pub unsafe fn read_raw(p: *const i32) -> i32 {
    unsafe { *p }
}

pub fn undocumented() {}
