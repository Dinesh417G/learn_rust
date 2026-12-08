// 3.10 Tokio's Mutex and RwLock: await the lock, no unwrap (no poisoning).
use std::sync::Arc;
use std::sync::atomic::{AtomicUsize, Ordering};
use tokio::sync::{Mutex, RwLock};

static TICKS: AtomicUsize = AtomicUsize::new(0); // atomics: exactly as with threads

#[tokio::main]
async fn main() {
    let counter = Arc::new(Mutex::new(0));
    let notes = Arc::new(RwLock::new(Vec::<String>::new()));

    let mut jobs = Vec::new();
    for i in 0..100 {
        let counter = counter.clone();
        let notes = notes.clone();
        jobs.push(tokio::spawn(async move {
            TICKS.fetch_add(1, Ordering::Relaxed);
            let mut n = counter.lock().await; // "Tokio, wake me when it is mine"
            *n += 1;
            if i % 25 == 0 {
                notes.write().await.push(format!("job {i} was here"));
            }
        }));
    }
    for j in jobs {
        j.await.unwrap();
    }

    println!("counter = {}", *counter.lock().await);
    println!("atomic ticks = {}", TICKS.load(Ordering::Relaxed));
    println!("notes = {:?}", *notes.read().await);
}
