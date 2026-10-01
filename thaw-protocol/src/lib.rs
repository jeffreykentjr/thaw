pub mod seat;
pub mod spectator;
pub mod types;
pub mod wire;

/// Wire format version, read from Cargo.toml at compile time.
pub const VERSION: &str = env!("CARGO_PKG_VERSION");

// Re-export everything at the crate root for convenience.
pub use seat::*;
pub use spectator::*;
pub use types::*;
pub use wire::*;
