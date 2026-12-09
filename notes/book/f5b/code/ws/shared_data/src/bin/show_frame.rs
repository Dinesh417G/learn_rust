// not in the video: one bincode message, byte by byte.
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
    println!("header  {:?}", &bytes[0..12]);
    let p = &bytes[12..n - 4];
    println!("payload {} bytes:", p.len());
    println!("  enum variant {:?}", &p[0..4]);
    println!("  collector_id {:?}", &p[4..20]);
    println!("  total_memory {:?}", &p[20..28]);
    println!("  used_memory  {:?}", &p[28..36]);
    println!("  average_cpu  {:?}", &p[36..40]);
    println!("crc     {:?}", &bytes[n - 4..]);
    let (_, back) = decode_v1(&bytes);
    println!("decoded: {back:?}");
}
