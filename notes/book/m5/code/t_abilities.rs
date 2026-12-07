// Three abilities, three vehicles, each vehicle picks the abilities it has.
trait Fly   { fn fly(&self)   { println!("  flies"); } }
trait Float { fn float(&self) { println!("  floats"); } }
trait Drive { fn drive(&self) { println!("  drives on the road"); } }

struct Seaplane;      // flies + floats
struct FlyingCar;     // flies + drives
struct Amphibian;     // floats + drives

impl Fly for Seaplane {}   impl Float for Seaplane {}
impl Fly for FlyingCar {}  impl Drive for FlyingCar {}
impl Float for Amphibian {} impl Drive for Amphibian {}

fn main() {
    println!("seaplane:");   Seaplane.fly();  Seaplane.float();
    println!("flying car:"); FlyingCar.fly(); FlyingCar.drive();
    println!("amphibian:");  Amphibian.float(); Amphibian.drive();
}
