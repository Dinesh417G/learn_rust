// The video's RedFox / Noisy slide (1.5.3), told as a vehicle. Line for line:
// RedFox -> Car, enemy/life -> running/fuel, Noisy -> Horn, get_noise -> get_sound.
struct Car {               // the vehicle and its own parts
    running: bool,
    fuel: u32,
}

trait Horn {                        // rule book: every vehicle can tell its horn sound
    fn get_sound(&self) -> &str;    // the button GIVES BACK a word (-> &str), no wiring here
}

impl Horn for Car {                         // Car's workshop wiring
    fn get_sound(&self) -> &str { "beep" }  // Car's answer when the button is pressed
}

fn main() {
    let swift = Car { running: true, fuel: 40 };
    println!("swift: {}", swift.get_sound());   // main decides what to do with the word
    println!("running {}, fuel {} l", swift.running, swift.fuel);
}
