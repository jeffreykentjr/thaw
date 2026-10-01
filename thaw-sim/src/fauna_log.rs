//! The fauna log (`--fauna-log <path>`, `p3_design.md` section 5.3): one
//! JSON line per fauna spawn, skipped spawn, hunt, disengagement, strike,
//! repel completion, repel, departure, and scientist exhaustion and
//! recovery. P3's readouts read it (`tools/experiments/p3_readouts.py`), so
//! no fauna field is added to the metrics log the witness hashes. It
//! belongs to the process, like the metrics log: a snapshot does not save
//! it, and nothing is written without the flag.
//!
//! Every row has `tick` and `event`; the other fields are as listed in
//! `docs/reboot/p3_wp1_notes.md`.

use std::io::Write;
use std::path::Path;

use bevy_ecs::prelude::*;

#[derive(Resource)]
pub struct FaunaLog {
    file: std::fs::File,
}

impl FaunaLog {
    pub fn create(path: &Path) -> Result<Self, String> {
        let file = std::fs::File::create(path)
            .map_err(|e| format!("cannot create fauna log {}: {e}", path.display()))?;
        Ok(Self { file })
    }

    /// Write one row: `tick` and `event`, then the fields of `fields` (a
    /// JSON object).
    pub fn row(&mut self, tick: u64, event: &str, fields: serde_json::Value) {
        let mut row = serde_json::json!({ "tick": tick, "event": event });
        if let (Some(row), serde_json::Value::Object(fields)) = (row.as_object_mut(), fields) {
            row.extend(fields);
        }
        if let Err(e) = writeln!(self.file, "{row}") {
            eprintln!("thaw: fauna log write error: {e}");
        }
    }
}

/// Write a row when the log exists.
pub fn log_row(
    log: &mut Option<ResMut<FaunaLog>>,
    tick: u64,
    event: &str,
    fields: serde_json::Value,
) {
    if let Some(log) = log.as_mut() {
        log.row(tick, event, fields);
    }
}
