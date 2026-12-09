//! One `Renderer` type for the rest of the program; which file builds it is decided by features and target.

/// The interface every backend keeps.
pub trait Backend {
    fn name(&self) -> &'static str;
    fn draw_layer(&self, layer: u32) -> String;
}

#[cfg(all(feature = "crossterm", not(feature = "opengl")))]
mod text;
#[cfg(all(feature = "crossterm", not(feature = "opengl")))]
pub use text::Renderer;

#[cfg(all(feature = "opengl", not(target_arch = "wasm32")))]
mod native_gl;
#[cfg(all(feature = "opengl", not(target_arch = "wasm32")))]
pub use native_gl::Renderer;

#[cfg(all(feature = "opengl", target_arch = "wasm32"))]
mod web_gl;
#[cfg(all(feature = "opengl", target_arch = "wasm32"))]
pub use web_gl::Renderer;

#[cfg(not(any(feature = "crossterm", feature = "opengl")))]
compile_error!("no backend: build with --features crossterm or --features opengl");
