// 2.4.4: a constructor (new) and a destructor (Drop) that both print.
struct MyStruct {
    n: i32,
}

impl MyStruct {
    fn new(n: i32) -> Self {
        println!("Constructing {n}");
        Self { n }
    }
}

impl Drop for MyStruct {
    fn drop(&mut self) {
        println!("Dropping {}", self.n);
    }
}

struct HasDroppables {
    _x: MyStruct,
}

fn move_me(_x: MyStruct) {
    // takes ownership and does nothing: x ends here
}

fn borrow_me(_x: &MyStruct) {
    // only borrows: nothing is dropped here
}

fn main() {
    let x = MyStruct::new(1);
    {
        let _y = MyStruct::new(2);
    }
    borrow_me(&x);
    println!("Back from borrow_me");
    move_me(x);
    println!("Back from move_me");
    let _has_drop = HasDroppables { _x: MyStruct::new(4) };
    println!("Ending the main function");
}
