// 2.1: what a clone costs, against a reference and an Arc.
use std::sync::Arc;
use std::time::Instant;

#[derive(Clone)]
struct BuildLog {
    lines: Vec<String>,
}

fn count_faults_owned(log: BuildLog) -> usize {
    log.lines.iter().filter(|l| l.contains("FAULT")).count()
}

fn count_faults(log: &BuildLog) -> usize {
    log.lines.iter().filter(|l| l.contains("FAULT")).count()
}

fn count_faults_shared(log: Arc<BuildLog>) -> usize {
    log.lines.iter().filter(|l| l.contains("FAULT")).count()
}

fn main() {
    let log = BuildLog {
        lines: (0..1_000_000)
            .map(|i| if i % 1000 == 0 { format!("layer {i} FAULT o2") } else { format!("layer {i} ok") })
            .collect(),
    };

    let now = Instant::now();
    let faults = count_faults_owned(log.clone());
    println!("clone, then give away: {faults} faults in {:>9} us", now.elapsed().as_micros());

    let now = Instant::now();
    let faults = count_faults(&log);
    println!("lend a reference:      {faults} faults in {:>9} us", now.elapsed().as_micros());

    let shared = Arc::new(log);
    let now = Instant::now();
    let faults = count_faults_shared(Arc::clone(&shared));
    println!("clone the Arc:         {faults} faults in {:>9} us", now.elapsed().as_micros());

    let now = Instant::now();
    let copy = Arc::clone(&shared);
    println!("Arc::clone alone:      {:>9} ns, strong count {}", now.elapsed().as_nanos(), Arc::strong_count(&copy));
    let now = Instant::now();
    let deep = (*shared).clone();
    println!("deep clone alone:      {:>9} us, {} lines copied", now.elapsed().as_micros(), deep.lines.len());
}
