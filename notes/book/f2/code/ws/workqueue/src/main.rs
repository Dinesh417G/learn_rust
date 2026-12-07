// 2.16 A work queue: jobs go into one shared queue; whichever worker is free takes the next.
use once_cell::sync::Lazy;
use std::collections::VecDeque;
use std::sync::Mutex;
use std::time::Duration;

static WORK_QUEUE: Lazy<Mutex<VecDeque<String>>> = Lazy::new(|| Mutex::new(VecDeque::new()));

fn main() {
    // workers from the command line (default 2); available_parallelism() would give every core
    let cpu_count: usize = std::env::args().nth(1).and_then(|a| a.parse().ok()).unwrap_or(2);
    let mut threads = Vec::with_capacity(cpu_count);
    let mut broadcast = Vec::with_capacity(cpu_count);

    for cpu in 0..cpu_count {
        let (tx, rx) = std::sync::mpsc::channel::<()>(); // no data: only "wake up"
        broadcast.push(tx);

        let thread = std::thread::spawn(move || {
            while rx.recv().is_ok() {
                let mut lock = WORK_QUEUE.lock().unwrap();
                if let Some(work) = lock.pop_front() {
                    std::mem::drop(lock); // let go of the queue at once
                    println!("CPU {cpu} got work: {work}");
                    std::thread::sleep(Duration::from_secs(2)); // pretend to work
                    println!("CPU {cpu} finished");
                } else {
                    println!("CPU {cpu} found no work");
                }
            }
        });
        threads.push(thread);
    }

    // The video loops forever. Here: 10 ticks, then close the channels so the workers stop.
    for _tick in 0..10 {
        let sent = {
            let mut lock = WORK_QUEUE.lock().unwrap();
            let len = lock.len();
            println!("There are {len} items in the queue");
            if len < 5 {
                lock.push_back("Hello".to_string());
                true
            } else {
                false
            }
        };
        if sent {
            broadcast.iter().for_each(|tx| tx.send(()).unwrap());
        }
        std::thread::sleep(Duration::from_secs(1));
    }
    drop(broadcast);
    for t in threads {
        t.join().unwrap();
    }
    println!("left in the queue: {}", WORK_QUEUE.lock().unwrap().len());
}
