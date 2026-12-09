// 1.1: the same program after taking Clippy's advice.
fn main() {
    let numbers: Vec<i32> = (0..100).collect();
    for item in &numbers {
        println!("{item}");
    }
}

// Kept on purpose: the jog command will call it in stage S2.
#[allow(dead_code)]
fn ignore_me() {}
