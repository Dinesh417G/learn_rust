// 2.5.7: the REST API. Three GET endpoints that read the timeseries table and answer in JSON.
use axum::{Extension, Json, extract::Path};
use serde::Serialize;
use sqlx::{FromRow, SqlitePool};

#[derive(FromRow, Debug, Serialize)]
pub struct DataPoint {
    id: i32,
    collector_id: String,
    received: i64, // Unix seconds; the chrono crate could turn it into a date
    total_memory: i64,
    used_memory: i64,
    average_cpu: f32,
}

// the video's first try: stream the rows one by one and print them on the server's console
pub async fn print_all(Extension(pool): Extension<SqlitePool>) {
    use futures::TryStreamExt;
    let mut rows = sqlx::query_as::<_, DataPoint>("SELECT * FROM timeseries").fetch(&pool);
    while let Some(row) = rows.try_next().await.unwrap() {
        println!("{row:?}");
    }
}

// every reading ever stored, as JSON: fine for a test, not for millions of rows
pub async fn show_all(Extension(pool): Extension<SqlitePool>) -> Json<Vec<DataPoint>> {
    let rows = sqlx::query_as::<_, DataPoint>("SELECT * FROM timeseries")
        .fetch_all(&pool)
        .await
        .unwrap();
    Json(rows)
}

#[derive(FromRow, Debug, Serialize)]
pub struct Collector {
    collector_id: String,
    last_seen: i64,
}

// each collector once, with the time it last reported
pub async fn show_collectors(Extension(pool): Extension<SqlitePool>) -> Json<Vec<Collector>> {
    const SQL: &str = "SELECT collector_id, MAX(received) AS last_seen FROM timeseries GROUP BY collector_id";
    Json(sqlx::query_as::<_, Collector>(SQL).fetch_all(&pool).await.unwrap())
}

// the readings of one collector, oldest first; the id comes from the URL
pub async fn collector_data(
    Extension(pool): Extension<SqlitePool>,
    Path(uuid): Path<String>,
) -> Json<Vec<DataPoint>> {
    let rows = sqlx::query_as::<_, DataPoint>("SELECT * FROM timeseries WHERE collector_id = $1 ORDER BY received")
        .bind(uuid)
        .fetch_all(&pool)
        .await
        .unwrap();
    Json(rows)
}
