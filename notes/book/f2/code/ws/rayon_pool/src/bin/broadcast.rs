// 2.20 spawn_broadcast: one copy of the job on every thread of the pool, each told its index.
fn main() {
    let pool = rayon::ThreadPoolBuilder::new().num_threads(4).build().unwrap();
    pool.scope(|scope| {
        scope.spawn_broadcast(|_scope, ctx| {
            println!("Hello from broadcast thread {}", ctx.index());
        });
    });
}
