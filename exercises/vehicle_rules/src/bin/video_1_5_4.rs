// ▶ 1.5.4 Exercise I - Traits, retold as a paint shop (2026-12-07).
// The video solves exercise i_traits step by step; same steps, vehicles instead of hats.
// Full clean capture 2026-12-07: his 1b is a match with ranges, as here.

// 1a. The rule: every painted thing can tell its colour.
trait Paint {
    fn color(&self) -> String;
}

struct Car {
    size: i32,
}

// 1b. Car's wiring: size 0-5 red, 6 or 7 green, anything else blue.
impl Paint for Car {
    fn color(&self) -> String {
        match self.size {
            0..=5 => "red",      // 0 through 5, both ends in
            6 | 7 => "green",    // 6 or 7
            _ => "blue",         // every other size
        }
        .to_string()             // no semicolon: the tail expression is returned
    }
}

// 3. A second rule replaces the old is_even() function: odd-even plate rule.
trait EvenOdd {
    fn is_even(&self) -> bool;
}
impl EvenOdd for i32 {
    fn is_even(&self) -> bool {
        self % 2 == 0
    }
}

// 2. The Paint rule on a plain number (a plate number): even = orange, odd = purple.
impl Paint for i32 {
    fn color(&self) -> String {
        if self.is_even() {          // 3. method call: the dot does the * for you
            "orange".to_string()
        } else {
            "purple".to_string()
        }
    }
}

// 1c. Given code: takes three &Car and asks each for its colour.
fn describe_three_cars(c1: &Car, c2: &Car, c3: &Car) {
    for car in [c1, c2, c3] {
        let largeness = if car.size < 3 { "small" } else if car.size < 9 { "medium" } else { "large" };
        println!("The {} car is {}", largeness, car.color());
    }
}

// Challenge (yours): fn fortune<T: Paint>(item: T) that prints
// "The color I see in your future is ..." for anything with the Paint rule.

fn main() {
    let small = Car { size: 2 };
    let medium = Car { size: 7 };
    let large = Car { size: 100 };
    describe_three_cars(&small, &medium, &large);
    println!("4 is {}", 4.color());
    println!("5 is {}", 5.color());
}
