// 3.14: let sqlx map each row straight into a struct.
use sqlx::FromRow;

#[derive(Debug, FromRow)]
#[allow(dead_code)]
struct Message {
    id: i64,         // field names must match the column names
    message: String,
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    dotenvy::dotenv()?;
    let db_url = std::env::var("DATABASE_URL")?;
    let pool = sqlx::SqlitePool::connect(&db_url).await?;

    let messages = sqlx::query_as::<_, Message>("SELECT id, message FROM messages")
        .fetch_all(&pool)
        .await?;
    println!("{messages:?}");
    Ok(())
}
