// Slide "Dropping Data", as typed on the slide (`let d = MyDrop;` then `d(1)`).
struct MyDrop(i32);

impl Drop for MyDrop {
    fn drop(&mut self) {
        println!("Dropping: {}", self.0);
    }
}

fn do_it(d: MyDrop) {
    println!("Doing it: {}", d.0);
}

fn main() {
    let d = MyDrop;
    let handle = std::thread::spawn(move || do_it(d(1)));
    handle.join().unwrap();
    println!("Program Ending");
}
