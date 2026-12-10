// config_nested.rs: the nested section the video describes in words (a [network_config] heading in the TOML),
// and the validation function the teacher says he likes to add at the end
use config::Config;
use serde::Deserialize;

#[derive(Debug, Deserialize)]
struct NetworkConfig {
    address: String,
    port: u16,
}

#[derive(Debug, Deserialize)]
struct MyConfig {
    test_toml: String,
    network_config: NetworkConfig,
}

impl MyConfig {
    fn validate(&self) -> Result<(), String> {
        if self.network_config.port < 1024 {
            return Err(format!("port {} is reserved, pick 1024 or above", self.network_config.port));
        }
        Ok(())
    }
}

fn main() {
    let _ = dotenvy::dotenv();

    let settings_reader = Config::builder()
        .add_source(config::File::with_name("settings").required(false))
        .add_source(config::Environment::with_prefix("APP"))
        .build()
        .unwrap();

    let settings = match settings_reader.try_deserialize::<MyConfig>() {
        Ok(s) => s,
        Err(e) => {
            println!("settings refused: {e}");
            return;
        }
    };
    match settings.validate() {
        Ok(()) => println!("{settings:#?}"),
        Err(e) => println!("settings refused: {e}"),
    }
}
