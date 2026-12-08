// 3.14: a stream: one row at a time, awaited, instead of the whole Vec.
use futures::TryStreamExt;
use sqlx::FromRow;

#[derive(Debug, FromRow)]
#[allow(dead_code)]
struct Message {
    id: i64,
    message: String,
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    dotenvy::dotenv()?;
    let db_url = std::env::var("DATABASE_URL")?;
    let pool = sqlx::SqlitePool::connect(&db_url).await?;

    let mut message_stream =
        sqlx::query_as::<_, Message>("SELECT id, message FROM messages").fetch(&pool);
    while let Some(message) = message_stream.try_next().await? {
        println!("{message:?}");
    }
    Ok(())
}
