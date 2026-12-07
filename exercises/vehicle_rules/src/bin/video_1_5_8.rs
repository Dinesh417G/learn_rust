// ▶ 1.5.8 Exercise K - Enums, retold as a service station (2026-12-07).
// Same steps as exercise k_enums: fruit/snacks -> keys/services.

// 3. Given function: Ok on the right key, Err with a message otherwise.
fn start_engine(key: i32) -> Result<i32, String> {
    if key == 1 {
        Ok(100)
    } else {
        Err(format!("I wanted key 1 and you gave me {key} :("))
    }
}

// 2. if let inside a function: act on Some, do nothing on None.
fn inspect(bay: Option<&str>) {
    if let Some(plate) = bay {
        println!("You passed in {plate}");
    }
}

// 4. Three services: no data, one number, an anonymous struct.
enum Service {
    Wash,
    Fuel(u8),
    Repair { tyres: bool, oil: bool },
}

// 5. A method on the enum: match self, one price per variant.
impl Service {
    fn price(self) -> u8 {
        match self {
            Service::Wash => 5,
            Service::Fuel(litres) => 2 * litres,
            Service::Repair { tyres, oil } => 10 + if tyres { 1 } else { 0 } + if oil { 2 } else { 0 },
        }
    }
}

fn main() {
    // 1. is_some + unwrap
    let spare: Option<&str> = Some("TN09");
    if spare.is_some() {
        let plate = spare.unwrap();
        println!("{plate}");
    }
    // 2.
    inspect(None);
    inspect(Some("TN05"));
    // 3. match on a Result in a loop
    for key in vec![0, 1] {
        match start_engine(key) {
            Ok(x) => println!("The result was {x}"),
            Err(msg) => println!("{msg}"),
        }
    }
    // 4. if let on each variant
    let wash = Service::Wash;
    let fuel = Service::Fuel(18);
    let repair = Service::Repair { tyres: false, oil: true };
    if let Service::Fuel(l) = fuel {
        println!("Fuel order: {l} litres");
    }
    // 5.
    println!("A wash costs ${}", wash.price());
    println!("18 litres cost ${}", fuel.price());
    println!("A repair with oil costs ${}", repair.price());
}
