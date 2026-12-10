// Slide "Lock-Free Structures": DashMap, and three Crossbeam parts (AtomicCell, SegQueue, WaitGroup).
use crossbeam::atomic::AtomicCell;
use crossbeam::queue::SegQueue;
use crossbeam::sync::WaitGroup;
use dashmap::DashMap;
use std::thread;

fn main() {
    // DashMap: 8 threads write their own keys into one map, no Mutex in sight.
    let pins: DashMap<String, u32> = DashMap::new();
    thread::scope(|s| {
        for t in 0..8 {
            let pins = &pins;
            s.spawn(move || {
                for i in 0..1000 {
                    pins.insert(format!("t{t}.pin{i}"), i);
                }
            });
        }
    });
    println!("DashMap entries: {}", pins.len());

    // AtomicCell: an f64 shared between threads (std has no AtomicF64).
    let z = AtomicCell::new(0.0f64);
    println!("AtomicCell<f64> is lock-free: {}", AtomicCell::<f64>::is_lock_free());
    thread::scope(|s| {
        s.spawn(|| z.store(-0.2));
    });
    println!("z = {}", z.load());

    // SegQueue: a lock-free work queue, 4 producers.
    let q = SegQueue::new();
    thread::scope(|s| {
        for t in 0..4 {
            let q = &q;
            s.spawn(move || (0..250).for_each(|i| q.push(t * 1000 + i)));
        }
    });
    println!("SegQueue length: {}", q.len());

    // WaitGroup: wait for 5 workers without keeping their handles.
    let wg = WaitGroup::new();
    for n in 0..5 {
        let wg = wg.clone();
        thread::spawn(move || {
            println!("worker {n} done");
            drop(wg);
        });
    }
    wg.wait();
    println!("all workers done");
}
