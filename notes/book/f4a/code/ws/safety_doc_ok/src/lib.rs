// 2.4.2: the same function with its # Safety heading in the doc comment.
/// Returns the third number of the slice.
///
/// # Safety
///
/// The slice must hold at least 3 numbers: this reads slot 2 without checking.
pub unsafe fn my_fn(v: &[i32]) -> i32 {
    unsafe { *v.get_unchecked(2) }
}
