// 2.4.9: our own iterator: a trait with one function, next.
struct Counter {
    count: u32,
    max: u32,
}

impl Counter {
    fn new(max: u32) -> Self {
        Counter { count: 0, max }
    }
}

impl Iterator for Counter {
    type Item = u32;

    fn next(&mut self) -> Option<Self::Item> {
        if self.count < self.max {
            self.count += 1; // count first, then hand it out: 1 to 10
            Some(self.count)
        } else {
            None
        }
    }
}

// we know exactly how many: a hint for the compiler, and .len() for us
impl ExactSizeIterator for Counter {
    fn len(&self) -> usize {
        self.max as usize
    }
}

fn main() {
    let numbers: Vec<u32> = Counter::new(10).collect();
    println!("{numbers:?}");
    println!("len {}", Counter::new(10).len());
    let total: u32 = Counter::new(10).filter(|n| n % 2 == 0).sum();
    println!("even ones add up to {total}");
}
