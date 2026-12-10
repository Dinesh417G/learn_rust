// build.rs: the course's line, with tonic_build:: -> tonic_prost_build:: (tonic 0.14 moved the prost code generator out)
fn main() -> Result<(), Box<dyn std::error::Error>> {
    tonic_prost_build::compile_protos("proto/streaming.proto")?;
    Ok(())
}
