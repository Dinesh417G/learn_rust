// 3.14: read the table the hard way: query, map each row, get columns by number.
use sqlx::Row;

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    // read .env and turn it into environment variables
    dotenvy::dotenv()?;
    let db_url = std::env::var("DATABASE_URL")?;

    // a connection pool: clone it and send it wherever the database is needed
    let pool = sqlx::SqlitePool::connect(&db_url).await?;

    let messages = sqlx::query("SELECT id, message FROM messages")
        .map(|row: sqlx::sqlite::SqliteRow| {
            let id: i64 = row.get(0);
            let message: String = row.get(1);
            (id, message)
        })
        .fetch_all(&pool)
        .await?;

    for (id, message) in messages {
        println!("{id}: {message}");
    }
    Ok(())
}
