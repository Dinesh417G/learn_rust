// 4: an enum with three kinds of data.  5: a price method on it.
enum Service {
    Wash,                                // no data
    Fuel(u8),                            // a tuple with one u8: litres
    Repair { tyres: bool, oil: bool },   // an anonymous struct
}
impl Service {
    fn price(self) -> u8 {               // takes the order itself (ownership)
        match self {
            Service::Wash => 5,
            Service::Fuel(litres) => 2 * litres,
            Service::Repair { tyres, oil } => 10 + if tyres { 1 } else { 0 } + if oil { 2 } else { 0 },
        }
    }
}
fn main() {
    let wash = Service::Wash;
    let fuel = Service::Fuel(18);
    let repair = Service::Repair { tyres: false, oil: true };
    if let Service::Repair { tyres, oil } = &repair {
        println!("repair: tyres {tyres}, oil {oil}");
    }
    println!("A wash costs ${}", wash.price());
    println!("18 litres cost ${}", fuel.price());
    println!("A repair with oil costs ${}", repair.price());
}
