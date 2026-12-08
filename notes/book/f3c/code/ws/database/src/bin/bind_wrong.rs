// 3.14 corner, as in the video: the two values bound in the wrong order.
async fn update_message(id: i64, message: &str, pool: &sqlx::SqlitePool) -> anyhow::Result<u64> {
    let result = sqlx::query("UPDATE messages SET message = ? WHERE id = ?")
        .bind(id) // goes into the FIRST ? : message = 4
        .bind(message) // goes into the SECOND ? : WHERE id = 'Updated Message'
        .execute(pool)
        .await?;
    Ok(result.rows_affected())
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    dotenvy::dotenv()?;
    let pool = sqlx::SqlitePool::connect(&std::env::var("DATABASE_URL")?).await?;
    let changed = update_message(4, "Updated Message", &pool).await?;
    println!("rows changed: {changed}");
    Ok(())
}
