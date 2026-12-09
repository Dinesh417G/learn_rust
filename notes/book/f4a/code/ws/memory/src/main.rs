// 2.4.3: one i32 on the heap, the C way (libc malloc / free).
fn allocate_memory_with_libc() {
    unsafe {
        // ask the C allocator for 4 bytes (one i32)
        let my_num: *mut i32 = libc::malloc(std::mem::size_of::<i32>()) as *mut i32;
        if my_num.is_null() {
            panic!("failed to allocate memory");
        }
        *my_num = 42; // write through the pointer
        assert_eq!(42, *my_num);
        println!("libc: {} bytes at {:p} hold {}", std::mem::size_of::<i32>(), my_num, *my_num);
        libc::free(my_num as *mut libc::c_void); // forget this and the memory leaks
    }
}

// 2.4.3: the same with Rust's own allocator (std::alloc). Layout = size + alignment.
fn allocate_memory_with_rust() {
    use std::alloc::{alloc, dealloc, Layout};
    unsafe {
        let layout = Layout::new::<u16>();
        let ptr = alloc(layout); // a *mut u8: raw bytes
        *ptr = 42;
        assert_eq!(42, *ptr);
        println!("rust: layout size {} align {}, {:p} holds {}", layout.size(), layout.align(), ptr, *ptr);
        dealloc(ptr, layout); // forget this and the memory leaks
    }
}

fn main() {
    allocate_memory_with_libc();
    allocate_memory_with_rust();
}
