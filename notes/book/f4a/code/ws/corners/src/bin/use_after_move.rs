// corner: x was moved into move_me (and dropped there). Using it after is refused.
struct MyStruct {
    n: i32,
}

fn move_me(_x: MyStruct) {}

fn main() {
    let x = MyStruct { n: 1 };
    move_me(x);
    println!("{}", x.n);
}
