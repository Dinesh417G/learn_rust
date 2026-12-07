struct Truck { axles: u32 }
impl Truck {
    fn class(&self) -> String {
        match self.axles {
            2 => "light",
            3 => "medium",
            4 => "heavy",
        }
        .to_string()
    }
}
fn main() {
    let t = Truck { axles: 2 };
    println!("{}", t.class());
}
