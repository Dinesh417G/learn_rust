// 2.4.14: calling C from Rust, and C calling Rust, in one program.
use std::ffi::{CStr, c_char};

// the C functions, declared by hand (bindgen could write this from the C header)
unsafe extern "C" {
    fn double_it(x: i32) -> i32;
    fn c_says_hello();
}

// the same function ported to Rust, to test one against the other
mod rust {
    pub fn double_it(x: i32) -> i32 {
        x * 2
    }
}

/// Called from C.
///
/// # Safety
///
/// `name` must point to a valid, zero-terminated C string.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn hello(name: *const c_char) {
    let name_cstr = unsafe { CStr::from_ptr(name) }; // the C part: trust the pointer
    let name = name_cstr.to_str().unwrap(); // from here on: safe Rust
    println!("Hello {name}");
}

fn main() {
    let from_c = unsafe { double_it(21) };
    println!("C says {from_c}, Rust says {}", rust::double_it(21));
    unsafe { c_says_hello() };
}

#[cfg(test)]
mod test {
    use super::*;

    #[test]
    fn same_answer() {
        for x in [0, 1, -7, 1000] {
            assert_eq!(unsafe { double_it(x) }, rust::double_it(x));
        }
    }
}
