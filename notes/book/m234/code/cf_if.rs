fn main() {
    let speed = 95;
    // no ( ) around the condition; the condition must be a real bool
    if speed > 100 {
        println!("too fast");
    } else if speed > 80 {
        println!("fast");
    } else {
        println!("fine");
    }
    // if is an EXPRESSION: it gives a value. No ; inside, one ; after the }
    let message = if speed > 80 { "slow down" } else { "carry on" };
    println!("{message}");
    // instead of C's  x ? a : b  , and still readable when nested:
    let lane = if speed > 100 { "stop" } else if speed > 80 { "left lane" } else { "any lane" };
    println!("{lane}");
}
