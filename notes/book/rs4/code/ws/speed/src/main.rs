// speed.rs: not in the course. Two services on loopback inside one program: the course's hello as gRPC (tonic) and
// the same hello as REST + JSON (axum). One client each: N calls one after another, then N calls all at once.
use std::time::{Duration, Instant};

use axum::{Json, Router, routing::post};
use prost::Message;
use serde::{Deserialize, Serialize};
use tokio::task::JoinSet;
use tonic::{Request, Response, Status, transport::Server};

pub mod hello_world {
    tonic::include_proto!("hello");
}
use hello_world::greeter_client::GreeterClient;
use hello_world::greeter_server::{Greeter, GreeterServer};
use hello_world::{HelloReply, HelloRequest};

const N: usize = 2000;
const URL: &str = "http://127.0.0.1:3061/hello";

#[derive(Default)]
struct MyGreeter;

#[tonic::async_trait]
impl Greeter for MyGreeter {
    async fn say_hello(&self, request: Request<HelloRequest>) -> Result<Response<HelloReply>, Status> {
        Ok(Response::new(HelloReply { message: format!("Hello {}!", request.into_inner().name) }))
    }
}

#[derive(Serialize, Deserialize)]
struct Hello {
    name: String,
}

#[derive(Serialize, Deserialize)]
struct Reply {
    message: String,
}

async fn rest_hello(Json(req): Json<Hello>) -> Json<Reply> {
    Json(Reply { message: format!("Hello {}!", req.name) })
}

fn per_call(d: Duration) -> String {
    format!("{:>7.1} ms in all, {:>6.1} µs a call", d.as_secs_f64() * 1000.0, d.as_secs_f64() * 1e6 / N as f64)
}

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    tokio::spawn(Server::builder().add_service(GreeterServer::new(MyGreeter)).serve("127.0.0.1:50061".parse()?));
    let listener = tokio::net::TcpListener::bind("127.0.0.1:3061").await?;
    tokio::spawn(async move { axum::serve(listener, Router::new().route("/hello", post(rest_hello))).await });
    tokio::time::sleep(Duration::from_millis(300)).await;

    let grpc = GreeterClient::connect("http://127.0.0.1:50061").await?;
    let http = reqwest::Client::new();
    let body = Hello { name: "Tonic".into() };
    let ask = || HelloRequest { name: "Tonic".into() };
    println!(
        "request body: protobuf {} bytes, JSON {} bytes",
        ask().encode_to_vec().len(),
        serde_json::to_vec(&body)?.len()
    );

    for _ in 0..50 {
        // warm-up: connections open, code paths touched
        grpc.clone().say_hello(ask()).await?;
        http.post(URL).json(&body).send().await?.json::<Reply>().await?;
    }

    let t = Instant::now();
    for _ in 0..N {
        grpc.clone().say_hello(ask()).await?;
    }
    let g1 = t.elapsed();
    let t = Instant::now();
    for _ in 0..N {
        http.post(URL).json(&body).send().await?.json::<Reply>().await?;
    }
    let r1 = t.elapsed();
    println!("{N} calls one after another:");
    println!("  gRPC        {}", per_call(g1));
    println!("  REST + JSON {}", per_call(r1));

    let t = Instant::now();
    let mut set = JoinSet::new();
    for _ in 0..N {
        let mut c = grpc.clone();
        set.spawn(async move { c.say_hello(HelloRequest { name: "Tonic".into() }).await.is_ok() });
    }
    let g_ok = set.join_all().await.into_iter().filter(|ok| *ok).count();
    let g2 = t.elapsed();
    let t = Instant::now();
    let mut set = JoinSet::new();
    for _ in 0..N {
        let c = http.clone();
        set.spawn(async move {
            let body = Hello { name: "Tonic".into() };
            match c.post(URL).json(&body).send().await {
                Ok(r) => r.json::<Reply>().await.is_ok(),
                Err(_) => false,
            }
        });
    }
    let r_ok = set.join_all().await.into_iter().filter(|ok| *ok).count();
    let r2 = t.elapsed();
    println!("{N} calls all at once:");
    println!("  gRPC        {}   ({g_ok} answered)", per_call(g2));
    println!("  REST + JSON {}   ({r_ok} answered)", per_call(r2));
    Ok(())
}
