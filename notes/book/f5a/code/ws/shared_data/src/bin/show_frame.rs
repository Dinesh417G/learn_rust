// not in the video: one message, byte by byte, then a message damaged on the way.
use shared_data::{CollectorCommandV1, decode_v1, encode_v1};

fn main() {
    let command = CollectorCommandV1::SubmitData {
        collector_id: 1234,
        total_memory: 100,
        used_memory: 50,
        average_cpu_usage: 0.1,
    };
    let bytes = encode_v1(&command);
    let n = bytes.len();
    println!("{n} bytes on the wire");
    println!("magic   {:?}", &bytes[0..2]);
    println!("version {:?}", &bytes[2..4]);
    println!("time    {:?}", &bytes[4..8]);
    println!("size    {:?}", &bytes[8..12]);
    println!("payload {}", String::from_utf8_lossy(&bytes[12..n - 4]));
    println!("crc     {:?}", &bytes[n - 4..]);

    let (_, back) = decode_v1(&bytes);
    println!("decoded: {back:?}");

    let mut damaged = bytes.clone();
    damaged[30] ^= 0x01; // one bit flipped on a ropey line
    println!("payload now {}", String::from_utf8_lossy(&damaged[12..n - 4]));
    decode_v1(&damaged);
}
