//! 2.5.2: the shared data and the wire protocol, used by the collector and the server alike.
//! 2.5.9: the payload is now bincode instead of JSON; the frame around it is unchanged.
//! 3.1.1: the server answers: a CollectorResponseV1 travels back down the same connection.
//!
//! One message on the wire:
//! | bytes      | what                                  |
//! | 0-1        | magic number (u16, big-endian)        |
//! | 2-3        | protocol version (u16)                |
//! | 4-7        | timestamp, seconds since 1970 (u32)   |
//! | 8-11       | payload size in bytes (u32)           |
//! | 12..12+n   | payload (bincode)                     |
//! | last 4     | CRC32 of the payload (u32)            |
use serde::{Deserialize, Serialize};
use std::time::{SystemTime, UNIX_EPOCH};

pub const DATA_COLLECTOR_ADDRESS: &str = "127.0.0.1:9004";
const MAGIC_NUMBER: u16 = 1234; // the same combination as my luggage
const VERSION_NUMBER: u16 = 1;

fn unix_now() -> u32 {
    let start = SystemTime::now();
    let since_the_epoch = start.duration_since(UNIX_EPOCH).expect("Time went backwards");
    since_the_epoch.as_secs() as u32 // u32: the protocol breaks in 2106
}

#[derive(Serialize, Deserialize, Debug, Clone, PartialEq)]
pub enum CollectorCommandV1 {
    SubmitData {
        collector_id: u128, // the size of a UUID
        total_memory: u64,
        used_memory: u64,
        average_cpu_usage: f32,
    },
}

/// 3.1.1: what the server says back. The connection is already open and the frame already checked, so the
/// answer is plain bincode: no magic number, no CRC.
#[derive(Serialize, Deserialize, Debug, Clone, Copy, PartialEq)]
pub enum CollectorResponseV1 {
    Ack(u32), // room for a message number: "I got this one"
}

pub fn encode_response_v1(response: CollectorResponseV1) -> Vec<u8> {
    bincode::serialize(&response).unwrap()
}

pub fn decode_response_v1(bytes: &[u8]) -> CollectorResponseV1 {
    bincode::deserialize(bytes).unwrap()
}

pub fn encode_v1(command: &CollectorCommandV1) -> Vec<u8> {
    let payload_bytes = bincode::serialize(command).unwrap();
    let crc = crc32fast::hash(&payload_bytes);
    let payload_size = payload_bytes.len() as u32;
    let timestamp = unix_now();

    let mut result = Vec::with_capacity(140); // about one message: no reallocation while we fill it
    result.extend_from_slice(&MAGIC_NUMBER.to_be_bytes()); // network order
    result.extend_from_slice(&VERSION_NUMBER.to_be_bytes());
    result.extend_from_slice(&timestamp.to_be_bytes());
    result.extend_from_slice(&payload_size.to_be_bytes());
    result.extend_from_slice(&payload_bytes);
    result.extend_from_slice(&crc.to_be_bytes());
    result
}

pub fn decode_v1(bytes: &[u8]) -> (u32, CollectorCommandV1) {
    let magic_number = u16::from_be_bytes([bytes[0], bytes[1]]);
    let version_number = u16::from_be_bytes([bytes[2], bytes[3]]);
    let timestamp = u32::from_be_bytes([bytes[4], bytes[5], bytes[6], bytes[7]]);
    let payload_size = u32::from_be_bytes([bytes[8], bytes[9], bytes[10], bytes[11]]) as usize;
    let payload = &bytes[12..12 + payload_size];
    let crc = u32::from_be_bytes(bytes[12 + payload_size..16 + payload_size].try_into().unwrap());

    assert_eq!(magic_number, MAGIC_NUMBER);
    assert_eq!(version_number, VERSION_NUMBER);
    let computed_crc = crc32fast::hash(payload);
    assert_eq!(crc, computed_crc);

    (timestamp, bincode::deserialize(payload).unwrap())
}

#[cfg(test)]
mod test {
    use super::*;

    #[test]
    fn test_encode_decode() {
        let command = CollectorCommandV1::SubmitData {
            collector_id: 1234,
            total_memory: 100,
            used_memory: 50,
            average_cpu_usage: 0.1,
        };
        let encoded = encode_v1(&command);
        let (timestamp, decoded) = decode_v1(&encoded);
        assert_eq!(decoded, command);
        assert!(timestamp > 0);
    }

    #[test]
    fn test_encode_decode_response() {
        let response = CollectorResponseV1::Ack(123);
        let encoded = encode_response_v1(response);
        let decoded = decode_response_v1(&encoded);
        assert_eq!(decoded, response);
    }
}
