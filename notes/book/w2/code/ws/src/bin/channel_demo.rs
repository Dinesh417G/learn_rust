// Slide "A Quick Channel Demo".
fn main() {
    let (tx, rx) = std::sync::mpsc::channel();

    for i in 0..10 {
        let tx = tx.clone();
        std::thread::spawn(move || {
            tx.send(i).unwrap();
        });
    }

    for _ in 0..10 {
        print!("{} ", rx.recv().unwrap());
    }
    println!();
}
