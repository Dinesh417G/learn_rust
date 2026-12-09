// 2.5.7: the server Mk 2: the data collector stores every reading in SQLite, and Axum serves a small REST API
// over the same database pool, both in one program. 2.5.8 adds two web pages.
mod api;
mod collector;
mod web;
use axum::{Extension, Router, routing::get};

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    // where the database is: the .env file next to Cargo.toml
    dotenvy::dotenv()?;
    let db_url = std::env::var("DATABASE_URL")?;
    let pool = sqlx::SqlitePool::connect(&db_url).await?;

    // service 1: the collectors' door (a pool is made to be cloned)
    let handle = tokio::spawn(collector::data_collector(pool.clone()));

    // service 2: the web pages and the API on port 3000
    let app = Router::new()
        .route("/", get(web::index))
        .route("/collector.html", get(web::collector))
        .route("/api/print", get(api::print_all))
        .route("/api/all", get(api::show_all))
        .route("/api/collectors", get(api::show_collectors))
        .route("/api/collector/{uuid}", get(api::collector_data))
        .layer(Extension(pool));
    let listener = tokio::net::TcpListener::bind("127.0.0.1:3000").await?;
    axum::serve(listener, app).await?;

    handle.await??;
    Ok(())
}
