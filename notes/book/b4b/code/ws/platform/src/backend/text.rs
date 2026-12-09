use super::Backend;

pub struct Renderer;

impl Backend for Renderer {
    fn name(&self) -> &'static str {
        "TEXT backend (crossterm)"
    }
    fn draw_layer(&self, layer: u32) -> String {
        format!("layer {layer}: {}", "#".repeat(layer as usize))
    }
}
