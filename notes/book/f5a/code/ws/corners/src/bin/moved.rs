// 2.5.5: send_command takes the command by value, then the failed one should go back into the queue.
use shared_data::CollectorCommandV1;
use std::collections::VecDeque;

fn send_command(command: CollectorCommandV1) -> Result<(), ()> {
    let _bytes = shared_data::encode_v1(&command);
    Err(()) // pretend the server is down
}

fn main() {
    let mut send_queue: VecDeque<CollectorCommandV1> = VecDeque::new();
    while let Some(command) = send_queue.pop_front() {
        if send_command(command).is_err() {
            send_queue.push_front(command);
            break;
        }
    }
}
