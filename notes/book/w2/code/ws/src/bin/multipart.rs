// Slide "Improved Concurrency with Interior Mutability": one lock for everything vs one lock per part.
// Three workers each work 200 ms on their own part.
use std::sync::Mutex;
use std::thread;
use std::time::{Duration, Instant};

struct OneLock {
    all: Mutex<(String, String, String)>,
}

struct MultiPartThing {
    data: Mutex<String>,
    data2: Mutex<String>,
    data3: Mutex<String>,
}

fn work() {
    thread::sleep(Duration::from_millis(200));
}

fn main() {
    let one = OneLock { all: Mutex::new((String::new(), String::new(), String::new())) };
    let t = Instant::now();
    thread::scope(|s| {
        s.spawn(|| { let mut g = one.all.lock().unwrap(); work(); g.0.push_str("x"); });
        s.spawn(|| { let mut g = one.all.lock().unwrap(); work(); g.1.push_str("z"); });
        s.spawn(|| { let mut g = one.all.lock().unwrap(); work(); g.2.push_str("w"); });
    });
    println!("one Mutex for all three parts:  {} ms", t.elapsed().as_millis());

    let multi = MultiPartThing {
        data: Mutex::new(String::new()),
        data2: Mutex::new(String::new()),
        data3: Mutex::new(String::new()),
    };
    let t = Instant::now();
    thread::scope(|s| {
        s.spawn(|| { let mut g = multi.data.lock().unwrap(); work(); g.push_str("x"); });
        s.spawn(|| { let mut g = multi.data2.lock().unwrap(); work(); g.push_str("z"); });
        s.spawn(|| { let mut g = multi.data3.lock().unwrap(); work(); g.push_str("w"); });
    });
    println!("one Mutex per part (MultiPart): {} ms", t.elapsed().as_millis());
}
