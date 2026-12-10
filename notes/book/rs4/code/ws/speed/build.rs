// build.rs: compiles the course's hello.proto from the hello_tonic package
fn main() -> Result<(), Box<dyn std::error::Error>> {
    tonic_prost_build::compile_protos("../hello_tonic/proto/hello.proto")?;
    Ok(())
}
