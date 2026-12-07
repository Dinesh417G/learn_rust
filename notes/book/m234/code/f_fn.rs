fn main() {
    // main can stay on top: functions may be written below the code that calls them.
    let litres = fuel_needed(120, 8);
    println!("need {litres} l");
    println!("need {} l", fuel_needed_return(120, 8));
}

// fn, snake_case name, parameters `name: type`, return type after ->
fn fuel_needed(km: u32, km_per_litre: u32) -> u32 {
    km / km_per_litre           // tail expression: no semicolon = handed back
}

fn fuel_needed_return(km: u32, km_per_litre: u32) -> u32 {
    return km / km_per_litre;   // the same, the long way
}
