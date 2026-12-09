// 2.4.7: what #[derive(Debug)] writes for you, written out by hand.
use std::fmt;

struct Point {
    x: i32,
    y: i32,
}

impl fmt::Debug for Point {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.debug_struct("Point").field("x", &self.x).field("y", &self.y).finish()
    }
}

fn main() {
    let p = Point { x: 1, y: 2 };
    println!("{p:?}");
    println!("{p:#?}");
}
