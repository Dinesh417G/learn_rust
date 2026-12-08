// 3.6 handle the error you care about, catch all the rest with _.
use std::path::Path;

fn main() {
    let my_file = Path::new("myfile.txt");
    let contents = std::fs::read_to_string(my_file);
    match contents {
        Ok(contents) => println!("{contents}"),
        Err(e) => match e.kind() {
            std::io::ErrorKind::NotFound => println!("File not found - myfile.txt"),
            _ => println!("Error: {e:#?}"),
        },
    }
}
