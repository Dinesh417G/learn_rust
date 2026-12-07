fn main() {
    let letter = 'A';
    let tamil = 'த';
    let euro = '€';
    println!("{letter} {tamil} {euro}");
    println!("a char is always {} bytes", std::mem::size_of::<char>());
    println!("the same letter inside a String: {} bytes", "த".len());
}
