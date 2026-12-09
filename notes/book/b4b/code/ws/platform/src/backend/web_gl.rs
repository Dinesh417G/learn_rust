use super::Backend;

pub struct Renderer;

impl Backend for Renderer {
    fn name(&self) -> &'static str {
        "WEBGL backend (in the browser)"
    }
    fn draw_layer(&self, layer: u32) -> String {
        format!("layer {layer}: {}", "<>".repeat(layer as usize))
    }
}
