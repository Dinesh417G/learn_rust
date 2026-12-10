// loadtest <url> <connections> <seconds>: that many tasks ask for the url again and again, each on its own
// kept-alive connection, until the time is up. Prints requests per second and the latency spread.
use std::time::{Duration, Instant};

#[tokio::main]
async fn main() {
    let args: Vec<String> = std::env::args().collect();
    let url = args[1].clone();
    let connections: usize = args[2].parse().unwrap();
    let seconds: u64 = args[3].parse().unwrap();
    let client = reqwest::Client::new();
    let stop = Instant::now() + Duration::from_secs(seconds);
    let start = Instant::now();
    let mut tasks = Vec::new();
    for _ in 0..connections {
        let (client, url) = (client.clone(), url.clone());
        tasks.push(tokio::spawn(async move {
            let (mut times, mut errors) = (Vec::new(), 0u32);
            while Instant::now() < stop {
                let t = Instant::now();
                let ok = match client.get(&url).send().await {
                    Ok(r) => r.status().is_success() && r.bytes().await.is_ok(),
                    Err(_) => false,
                };
                if ok { times.push(t.elapsed()) } else { errors += 1 }
            }
            (times, errors)
        }));
    }
    let (mut all, mut errors) = (Vec::new(), 0);
    for t in tasks {
        let (times, e) = t.await.unwrap();
        all.extend(times);
        errors += e;
    }
    let secs = start.elapsed().as_secs_f64();
    all.sort();
    let pick = |p: f64| all[((all.len() - 1) as f64 * p) as usize].as_secs_f64() * 1000.0;
    println!("{connections} connections, {secs:.1} s: {} answers, {errors} errors, {:.0} requests/s",
             all.len(), all.len() as f64 / secs);
    println!("latency: fastest {:.2} ms, median {:.2} ms, 99% under {:.2} ms, slowest {:.2} ms",
             pick(0.0), pick(0.5), pick(0.99), pick(1.0));
}
