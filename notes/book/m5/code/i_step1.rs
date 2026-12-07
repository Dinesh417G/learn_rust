// 1a: the rule. 1b: Car's wiring. 1c: the given code runs.
trait Paint {
    fn color(&self) -> String;
}
struct Car { size: i32 }

impl Paint for Car {
    fn color(&self) -> String {
        match self.size {
            0..=5 => "red",      // 0 through 5
            6 | 7 => "green",    // 6 or 7
            _ => "blue",         // anything else
        }
        .to_string()             // no ; : this value is handed back
    }
}

fn describe_three_cars(c1: &Car, c2: &Car, c3: &Car) {
    for car in [c1, c2, c3] {
        let largeness = if car.size < 3 { "small" } else if car.size < 9 { "medium" } else { "large" };
        println!("The {} car is {}", largeness, car.color());
    }
}

fn main() {
    describe_three_cars(&Car { size: 2 }, &Car { size: 7 }, &Car { size: 100 });
}
