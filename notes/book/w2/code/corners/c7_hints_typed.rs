// The Arc slide's line typed WITH the editor's grey hint `data:` in it.
use std::sync::Arc;

struct MyDrop(i32);

fn main() {
    let my_shared = Arc::new(data: MyDrop(1));
    println!("{}", my_shared.0);
}
