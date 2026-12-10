// config_typed.rs: config_minimal.rs with the strongly typed MyConfig the video types at the end of lesson 5.2
use config::Config;
use serde::Deserialize;

#[derive(Debug, Deserialize)]
struct MyConfig {
    test_toml: String,
    test: String,
}

fn main() {
    // Ignore the result of loading .env --- it's ok if it doesn't exist
    let _ = dotenvy::dotenv();

    let settings_reader = Config::builder()
        .add_source(config::File::with_name("settings").required(false))
        .add_source(config::Environment::with_prefix("APP"))
        .build()
        .unwrap();

    let settings = settings_reader.try_deserialize::<MyConfig>().unwrap();

    println!("{settings:?}");
}
