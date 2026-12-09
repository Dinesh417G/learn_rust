// 2.2: the OOP way (a trait per "has a", Any to find the other trait) and the composition way.
use std::any::Any;

// ---------- the OOP way ----------
trait HasName {
    fn name(&self) -> String;
    fn as_any(&self) -> &dyn Any;
}
trait HasAddress {
    fn address(&self) -> String;
}

struct OopEmployee {
    name: String,
    address: String,
}
impl HasName for OopEmployee {
    fn name(&self) -> String {
        self.name.clone()
    }
    fn as_any(&self) -> &dyn Any {
        self
    }
}
impl HasAddress for OopEmployee {
    fn address(&self) -> String {
        self.address.clone()
    }
}

// Needs both a name and an address: downcast to find out whether the named thing has an address.
fn label_oop(who: &dyn HasName) -> String {
    match who.as_any().downcast_ref::<OopEmployee>() {
        Some(e) => format!("{} / {}", who.name(), e.address()),
        None => format!("{} / (no address?)", who.name()),
    }
}

// ---------- composition ----------
struct Name {
    first: String,
    last: String,
}
struct Address {
    city: String,
}
struct Employee {
    name: Name,
    address: Option<Address>,
    salary: u32,
}
struct Department {
    title: String,
    staff: Vec<Employee>,
}
struct Company {
    departments: Vec<Department>,
}

impl Employee {
    // One &mut self reaches down into every part of itself.
    fn relocate(&mut self, city: &str, raise: u32) {
        self.address = Some(Address { city: city.to_string() });
        self.salary += raise;
        self.name.last = self.name.last.to_uppercase();
    }
    fn label(&self) -> String {
        let city = self.address.as_ref().map(|a| a.city.as_str()).unwrap_or("-");
        format!("{} {} / {} / {}", self.name.first, self.name.last, city, self.salary)
    }
}

fn main() {
    let e = OopEmployee { name: "Arun".into(), address: "Rustpur".into() };
    println!("OOP:         {}", label_oop(&e));

    let mut company = Company {
        departments: vec![Department {
            title: "Print shop".into(),
            staff: vec![Employee {
                name: Name { first: "Arun".into(), last: "Kumar".into() },
                address: None,
                salary: 100,
            }],
        }],
    };
    let arun = &mut company.departments[0].staff[0];
    println!("composition: {}", arun.label());
    arun.relocate("Rustpur", 20);
    println!("composition: {} ({})", arun.label(), company.departments[0].title);
}
