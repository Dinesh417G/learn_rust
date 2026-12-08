// 3.6 open a file that is not there, and look at the error.
use std::path::Path;

fn main() {
    let my_file = Path::new("myfile.txt");
    let contents = std::fs::read_to_string(my_file);
    match contents {
        Ok(contents) => println!("{contents}"),
        Err(e) => println!("{e:#?}"),
    }
}
