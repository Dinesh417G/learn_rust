fn hello_thread(n: &u32) {
    println!("Hello from thread {n}");
}

fn main() {
    let mut thread_handles = Vec::new();
    for i in 0..5 {
        let thread_handle = std::thread::spawn(|| hello_thread(&i)); // no move
        thread_handles.push(thread_handle);
    }
    thread_handles.into_iter().for_each(|h| h.join().unwrap());
}
