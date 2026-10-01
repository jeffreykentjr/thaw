//! The corruption log (`--corruption-log <path>`, `p4_design.md` section
//! 5.6): one JSON line per schedule, onset, stage change, mimic Noop,
//! spoiled deposit, assimilated arrival, extra drain, quarantine filed,
//! started and ended, refused deposit or send, and false message. P4's
//! readouts and scripted rule read it, so no corruption field is added to
//! the metrics log the witness hashes. It belongs to the process, like the
//! fauna log: a snapshot does not save it, and nothing is written without
//! the flag.
//!
//! Every row has `tick` and `event`; the other fields are listed in
//! `docs/reboot/p4_wp1_notes.md`.

use std::io::Write;
use std::path::Path;

use bevy_ecs::prelude::*;

#[derive(Resource)]
pub struct CorruptionLog {
    file: std::fs::File,
}

impl CorruptionLog {
    pub fn create(path: &Path) -> Result<Self, String> {
        let file = std::fs::File::create(path)
            .map_err(|e| format!("cannot create corruption log {}: {e}", path.display()))?;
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
            eprintln!("thaw: corruption log write error: {e}");
        }
    }
}

/// Write a row when the log exists.
pub fn log_row(
    log: &mut Option<ResMut<CorruptionLog>>,
    tick: u64,
    event: &str,
    fields: serde_json::Value,
) {
    if let Some(log) = log.as_mut() {
        log.row(tick, event, fields);
    }
}
