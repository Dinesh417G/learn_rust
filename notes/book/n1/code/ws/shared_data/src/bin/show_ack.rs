// not in the video: what an ACK looks like on the wire.
use shared_data::{CollectorResponseV1, decode_response_v1, encode_response_v1};

fn main() {
    for ack in [CollectorResponseV1::Ack(0), CollectorResponseV1::Ack(123)] {
        let bytes = encode_response_v1(ack);
        println!("{ack:?} -> {} bytes {bytes:?} -> {:?}", bytes.len(), decode_response_v1(&bytes));
    }
}
