// P01 · Z plate · the build plate of the metal printer.
// Top of travel 0.0 mm, floor -200.0 mm.
struct Axis {
    name: String,
    min: f64,
    max: f64,
    pos: f64,
}

fn main() {
    let mut z = Axis { name: "z".to_string(), min: -200.0, max: 0.0, pos: 0.0 };

    // Operator orders, one after the other.
    for order in [-0.04, -250.0, 10.0, -200.0] {
        if order >= z.min && order <= z.max {
            z.pos = order;
        } else {
            println!("refused {}", order);
        }

        println!("{} at {}", z.name, z.pos);
    }
}
