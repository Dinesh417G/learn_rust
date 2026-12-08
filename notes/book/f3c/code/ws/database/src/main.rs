// 3.14: migrations run by the program itself, an UPDATE with bound values, then the stream.
use futures::TryStreamExt;
use sqlx::FromRow;

#[derive(Debug, FromRow)]
#[allow(dead_code)]
struct Message {
    id: i64,
    message: String,
}

async fn update_message(id: i64, message: &str, pool: &sqlx::SqlitePool) -> anyhow::Result<()> {
    sqlx::query("UPDATE messages SET message = ? WHERE id = ?")
        .bind(message) // first ?
        .bind(id) // second ?
        .execute(pool)
        .await?;
    Ok(())
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    dotenvy::dotenv()?;
    let db_url = std::env::var("DATABASE_URL")?;
    let pool = sqlx::SqlitePool::connect(&db_url).await?;

    // run any migration this database has not seen yet (needs the pool)
    sqlx::migrate!("./migrations").run(&pool).await?;

    update_message(4, "Updated Message", &pool).await?;

    let mut message_stream =
        sqlx::query_as::<_, Message>("SELECT id, message FROM messages").fetch(&pool);
    while let Some(message) = message_stream.try_next().await? {
        println!("{message:?}");
    }
    Ok(())
}
