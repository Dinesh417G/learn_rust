// not in the video: the same reading as a JSON frame (Book 13) and as a bincode frame (2.5.9), side by side.
use shared_data::{CollectorCommandV1, encode_v1};

fn main() {
    let readings = [
        ("the unit test's reading", CollectorCommandV1::SubmitData {
            collector_id: 1234, total_memory: 100, used_memory: 50, average_cpu_usage: 0.1,
        }),
        ("a real reading", CollectorCommandV1::SubmitData {
            collector_id: 0x9a4c_2f1e_7b3d_4e58_a1c6_0d2b_8e7f_3a91,
            total_memory: 33_396_543_488, used_memory: 11_824_361_472, average_cpu_usage: 3.702652,
        }),
    ];
    for (what, reading) in readings {
        let json_frame = serde_json::to_vec(&reading).unwrap().len() + 16; // 12 header + payload + 4 CRC
        let bincode_frame = encode_v1(&reading).len();
        println!("{what}: JSON frame {json_frame} bytes, bincode frame {bincode_frame} bytes");
    }
    let frame = encode_v1(&readings_last());
    println!("bincode payload: {:?}", &frame[12..frame.len() - 4]);
}

fn readings_last() -> CollectorCommandV1 {
    CollectorCommandV1::SubmitData {
        collector_id: 0x9a4c_2f1e_7b3d_4e58_a1c6_0d2b_8e7f_3a91,
        total_memory: 33_396_543_488, used_memory: 11_824_361_472, average_cpu_usage: 3.702652,
    }
}
