//! The frobnicator: one example block of each kind.

/// Frobnicates a value. See also [`frobnicate_twice`].
///
/// ```ignore
/// documented::frobnicator::frobnicate(this_does_not_even_compile);
/// ```
///
/// ```no_run
/// // compiled, never run: it would loop forever
/// loop { documented::frobnicator::frobnicate(1); }
/// ```
///
/// ```skip
/// documented::frobnicator::frobnicate(this_does_not_compile_either);
/// ```
pub fn frobnicate(x: i32) -> i32 {
    x + 1
}
