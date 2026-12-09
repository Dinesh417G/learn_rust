// P02 · Laser · the fibre laser of the metal printer.
// Rated 400 W. Off = 0 W.
struct Laser {
    name: String,
    max: f64,
    power: f64,
}

fn main() {
    let mut laser = Laser { name: "laser".to_string(), max: 400.0, power: 0.0 };

    // Operator orders in watts, one after the other.
    for order in [200.0, 500.0, 0.0] {
        if order >= 0.0 && order <= laser.max {
            laser.power = order;
        } else {
            println!("refused {}", order);
            laser.power = 0.0;
        }

        println!("{} at {} W", laser.name, laser.power);
    }
}
