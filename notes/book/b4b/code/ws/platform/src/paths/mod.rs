//! Where the machine keeps its settings: one function name, one file per platform.

#[cfg(windows)]
mod windows;
#[cfg(windows)]
pub use windows::settings_file;

#[cfg(unix)]
mod unix;
#[cfg(unix)]
pub use unix::settings_file;

#[cfg(not(any(windows, unix)))]
mod other;
#[cfg(not(any(windows, unix)))]
pub use other::settings_file;
