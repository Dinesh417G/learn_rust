// 2.4.14: Rust for a C program to call. The header is one line: void hello(char *name);
use std::ffi::CStr;

/// # Safety
///
/// Use a valid C string.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn hello(name: *const libc::c_char) {
    let name_cstr = unsafe { CStr::from_ptr(name) };
    let name = name_cstr.to_str().unwrap();
    println!("Hello {name}");
}
