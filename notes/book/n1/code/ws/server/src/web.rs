// 2.5.8: the web pages. Each handler reads its HTML file from disk on every request (so an edit shows at once,
// without a rebuild) and returns it as Html. The pages' JavaScript then calls the REST API in api.rs.
use axum::response::Html;

pub async fn index() -> Html<String> {
    let path = std::path::Path::new("src/index.html");
    let content = tokio::fs::read_to_string(path).await.unwrap();
    Html(content)
}

pub async fn collector() -> Html<String> {
    let path = std::path::Path::new("src/collector.html");
    let content = tokio::fs::read_to_string(path).await.unwrap();
    Html(content)
}
