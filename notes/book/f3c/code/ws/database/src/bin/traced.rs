// 3.14: switch on a tracing subscriber and sqlx reports its own queries.
use sqlx::FromRow;

#[derive(Debug, FromRow)]
#[allow(dead_code)]
struct Message {
    id: i64,
    message: String,
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    tracing_subscriber::fmt::init();
    dotenvy::dotenv()?;
    let pool = sqlx::SqlitePool::connect(&std::env::var("DATABASE_URL")?).await?;
    let messages = sqlx::query_as::<_, Message>("SELECT id, message FROM messages")
        .fetch_all(&pool)
        .await?;
    println!("{} messages", messages.len());
    Ok(())
}
