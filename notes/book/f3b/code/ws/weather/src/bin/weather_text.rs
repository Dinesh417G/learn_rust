// 3.8 a REST client: one GET, the reply as plain text.
const URL: &str = "https://api.open-meteo.com/v1/forecast?latitude=38.9517&longitude=-92.3341&current_weather=true";

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let response = reqwest::get(URL).await?;
    println!("{}", response.text().await?);
    Ok(())
}
