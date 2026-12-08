// 3.8 the same reply, straight into Rust types with serde.
use serde::Deserialize;

const URL: &str = "https://api.open-meteo.com/v1/forecast?latitude=38.9517&longitude=-92.3341&current_weather=true";

#[derive(Deserialize, Debug)]
#[allow(dead_code)]
struct Weather {
    latitude: f64,
    longitude: f64,
    current_weather: CurrentWeather,
}

#[derive(Deserialize, Debug)]
#[allow(dead_code)]
struct CurrentWeather {
    temperature: f64,
    windspeed: f64,
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let response = reqwest::get(URL).await?;
    let weather: Weather = response.json().await?;
    println!("{weather:#?}");
    Ok(())
}
