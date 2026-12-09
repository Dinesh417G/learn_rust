// 2.4.8: new types for units, From (and the Into Rust gives you for free).
#[derive(Debug)]
struct Degrees(f32);

#[derive(Debug)]
struct Radians(f32);

impl From<Radians> for Degrees {
    fn from(rad: Radians) -> Self {
        Degrees(rad.0 * 180.0 / std::f32::consts::PI)
    }
}

impl From<Degrees> for Radians {
    fn from(deg: Degrees) -> Self {
        Radians(deg.0 * std::f32::consts::PI / 180.0)
    }
}

// takes degrees or radians: anything that can become Radians
fn sin(angle: impl Into<Radians>) -> f32 {
    let angle: Radians = angle.into();
    angle.0.sin()
}

fn main() {
    let behind_you = Degrees(180.0);
    let behind_you_radians = Radians::from(behind_you);
    println!("{behind_you_radians:?}");
    let back_again: Degrees = behind_you_radians.into();
    println!("{back_again:?}");
    println!("sin(90 degrees) = {}", sin(Degrees(90.0)));
    println!("sin(PI/2 radians) = {}", sin(Radians(std::f32::consts::FRAC_PI_2)));
}
