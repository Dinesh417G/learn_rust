// wire.rs: not in the course. Encodes the HelloRequest the client sends, to show the bytes protobuf puts on the wire
use prost::Message;

pub mod hello_world {
    tonic::include_proto!("hello");
}

fn main() {
    let request = hello_world::HelloRequest { name: "Tonic".into() };
    let bytes = request.encode_to_vec();
    println!("HelloRequest {{ name: \"Tonic\" }} -> {} bytes: {:02x?}", bytes.len(), bytes);
    let back = hello_world::HelloRequest::decode(bytes.as_slice()).unwrap();
    println!("decoded again: {back:?}");
    let empty = hello_world::HelloRequest { name: String::new() }.encode_to_vec();
    println!("HelloRequest {{ name: \"\" }} -> {} bytes", empty.len());
}
