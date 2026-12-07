fn read_line() -> String {
    let mut input = String::new();
    std::io::stdin().read_line(&mut input).unwrap();
    input.trim().to_string()
}

fn parkable_thread(n: u32) {
    loop {
        std::thread::park();
        println!("Thread {n} is unparked, briefly");
    }
}

fn main() {
    let mut threads = Vec::new();
    for n in 0..10 {
        let thread = std::thread::spawn(move || parkable_thread(n));
        threads.push(thread);
    }

    loop {
        println!("Enter a thread number to unpark, or q to quit");
        let input = read_line();
        if input == "q" {
            break;
        }
        if let Ok(number) = input.parse::<usize>() {
            if number < 10 {
                threads[number].thread().unpark();
            }
        }
    }
}
