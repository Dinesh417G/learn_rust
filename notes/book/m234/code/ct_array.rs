fn main() {
    // An array: values of the SAME type, a fixed number of them.
    let bays = [1, 2, 3];                 // written out
    let zeros = [0; 5];                   // value; how many
    let speeds: [u8; 3] = [40, 60, 80];   // type: [type; how many]
    println!("{:?} {:?} {:?}", bays, zeros, speeds);
    println!("bay 0 holds {}", speeds[0]);
}
