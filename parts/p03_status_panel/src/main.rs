// P03 · Status panel · one HMI line for every device of the metal printer.
// Rule (trait): every device on the panel must give a report.
trait Status {
    fn report(&self) -> String;
}

struct Axis {
    name: String,
    pos: f64,
}

struct Laser {
    name: String,
    power: f64,
}

// Wiring for the axis: done.
impl Status for Axis {
    fn report(&self) -> String {
        format!("{} at {}", self.name, self.pos)
    }
}

// Wiring for the laser: your job.
impl Status for Laser {
    fn report(&self) -> String {
        format!("{} at {} W", self.name, self.power)
    }
}

// The panel: takes any device that keeps the rule.
fn panel(device: &impl Status) {
    println!("{}", device.report());
}

fn main() {
    let z = Axis { name: "z".to_string(), pos: -200.0 };
    let laser = Laser { name: "laser".to_string(), power: 0.0 };

    panel(&z);
    panel(&laser);
}
