// envfile_why.rs: envfile.rs, but it prints what dotenvy::dotenv() returned instead of ignoring it with `let _`
fn main() {
    match dotenvy::dotenv() {
        Ok(path) => println!("dotenv() loaded {}", path.display()),
        Err(e) => println!("dotenv() failed: {e}"),
    }

    let testvar = std::env::var("TESTVAR").unwrap_or_else(|_| "default".to_string());
    println!("{testvar}");
}
