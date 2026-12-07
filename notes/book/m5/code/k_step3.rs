// 3: a function that may fail returns a Result; match handles both roads.
fn start_engine(key: i32) -> Result<i32, String> {
    if key == 1 {
        Ok(100)
    } else {
        Err(format!("I wanted key 1 and you gave me {key} :("))
    }
}
fn main() {
    for key in vec![0, 1] {
        match start_engine(key) {
            Ok(x) => println!("The result was {x}"),
            Err(msg) => println!("{msg}"),
        }
    }
}
