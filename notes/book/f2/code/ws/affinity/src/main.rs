// 2.17 Core affinity: one thread per core, each asks to be pinned to its own core.
fn main() {
    let core_ids = core_affinity::get_core_ids().unwrap();

    let handles = core_ids
        .into_iter()
        .map(|id| {
            std::thread::spawn(move || {
                let success = core_affinity::set_for_current(id);
                if success {
                    println!("Hello from a thread on core {id:?}");
                } else {
                    println!("Unable to set affinity to core {id:?}");
                }
            })
        })
        .collect::<Vec<_>>();

    for handle in handles {
        handle.join().unwrap();
    }
}
