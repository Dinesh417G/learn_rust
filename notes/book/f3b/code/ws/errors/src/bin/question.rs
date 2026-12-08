// 3.6 return the Result, pass the error up with ?
use std::path::Path;

fn maybe_read_a_file() -> Result<String, std::io::Error> {
    let my_file = Path::new("myfile.txt");
    std::fs::read_to_string(my_file) // same signature: the error passes straight through
}

fn file_to_uppercase() -> Result<String, std::io::Error> {
    let contents = maybe_read_a_file()?; // error? leave now with it. Ok? here is the String
    Ok(contents.to_uppercase())
}

fn main() {
    let _ = file_to_uppercase(); // "I do not care": ignore the Result on purpose

    if let Ok(content) = file_to_uppercase() {
        println!("Contents: {content}");
    }

    match file_to_uppercase() {
        Ok(content) => println!("Contents: {content}"),
        Err(e) => println!("Could not read it: {e}"),
    }
}
