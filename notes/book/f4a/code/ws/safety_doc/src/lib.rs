// 2.4.2: a public unsafe function in a library. Clippy asks for a # Safety section.
pub unsafe fn my_fn(v: &[i32]) -> i32 {
    unsafe { *v.get_unchecked(2) }
}
