// Slide 44's Advertisement without the async_trait crate (async fn in traits is stable since Rust 1.75)
trait Advertisement {
    async fn run(&self);
}

struct Modal;

impl Modal {
    async fn render_fullscreen(&self) { println!("render fullscreen"); }
    async fn remind_user_to_join_mailing_list(&self) { println!("join the mailing list!"); }
    async fn hide_for_now(&self) { println!("hide for now"); }
}

impl Advertisement for Modal {
    async fn run(&self) {
        self.render_fullscreen().await;
        for _ in 0..4u16 {
            remind_user_to_join_mailing_list(self).await;
        }
        self.hide_for_now().await;
    }
}

async fn remind_user_to_join_mailing_list(m: &Modal) {
    m.remind_user_to_join_mailing_list().await;
}

async fn show(ad: &impl Advertisement) {
    ad.run().await;
}

#[tokio::main]
async fn main() {
    show(&Modal).await;
}
