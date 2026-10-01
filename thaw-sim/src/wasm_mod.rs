//! Development-only WASM tick hook with one selected outpost-buffer capability.
//!
//! The guest sees the completed tick, one selected outpost buffer in
//! thousandths, and one saved i32. It returns a new saved i32 and a signed
//! buffer change in thousandths. No host functions are available.

use bevy_ecs::prelude::*;
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use wasmi::{Config, EnforcedLimits, Engine, Linker, Module, Store, StoreLimitsBuilder};

use crate::ecs::components::{Biofilter, Outpost, PowerGenerator, ThermalRegulator};
use crate::ecs::resources::SimClock;
use crate::mechanics::{MechanicDeclaration, access_type};
use std::any::TypeId;

pub const DECLARATION: MechanicDeclaration = MechanicDeclaration {
    id: "wasm_outpost_buffer_tick",
    reads: &["SimClock", "Outpost"],
    writes: &[
        "ThermalRegulator",
        "PowerGenerator",
        "Biofilter",
        "WasmModRuntime",
    ],
    prepared_reads: &[],
    prepared_writes: &[],
    deferred_writes: &[],
    streams: &[],
    observations: &[
        "Observation.outpost.thermal",
        "Observation.outpost.power",
        "Observation.outpost.biofilter",
    ],
    actions: &[],
    events: &[],
    snapshot_version: 1,
    certification: None,
};

pub fn access_types() -> [(TypeId, &'static str); 6] {
    [
        access_type::<SimClock>(),
        access_type::<Outpost>(),
        access_type::<ThermalRegulator>(),
        access_type::<PowerGenerator>(),
        access_type::<Biofilter>(),
        access_type::<WasmModRuntime>(),
    ]
}

const MAX_MODULE_BYTES: usize = 64 * 1024;
const FUEL_PER_TICK: u64 = 10_000;
const MAX_DELTA_MILLI: i32 = 1_000;

#[derive(Debug, Default, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum WasmModLane {
    Thermal,
    Power,
    #[default]
    Biofilter,
}

impl WasmModLane {
    fn is_biofilter(&self) -> bool {
        *self == Self::Biofilter
    }

    pub fn parse(value: &str) -> Result<Self, String> {
        match value {
            "thermal" => Ok(Self::Thermal),
            "power" => Ok(Self::Power),
            "biofilter" => Ok(Self::Biofilter),
            _ => Err(format!(
                "WASM mod lane must be thermal, power, or biofilter, got {value:?}"
            )),
        }
    }

    pub fn name(self) -> &'static str {
        match self {
            Self::Thermal => "thermal",
            Self::Power => "power",
            Self::Biofilter => "biofilter",
        }
    }
}

/// The complete guest-owned state saved between ticks. The digest rejects a
/// snapshot restored with different guest code, which could change its replay.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct WasmModState {
    pub module_sha256: [u8; 32],
    #[serde(default, skip_serializing_if = "WasmModLane::is_biofilter")]
    pub lane: WasmModLane,
    pub continuation: i32,
}

#[derive(Resource)]
pub struct WasmModRuntime {
    engine: Engine,
    module: Module,
    pub state: WasmModState,
}

impl WasmModRuntime {
    pub fn new(bytes: &[u8]) -> Result<Self, String> {
        Self::for_lane(bytes, WasmModLane::Biofilter)
    }

    pub fn for_lane(bytes: &[u8], lane: WasmModLane) -> Result<Self, String> {
        if bytes.len() > MAX_MODULE_BYTES {
            return Err(format!("WASM mod exceeds {MAX_MODULE_BYTES} bytes"));
        }
        let mut config = Config::default();
        config
            .consume_fuel(true)
            .allow_start_fn(false)
            .floats(false)
            .wasm_memory64(false)
            .enforced_limits(EnforcedLimits::strict());
        let engine = Engine::new(&config);
        let module = Module::new(&engine, bytes).map_err(|e| format!("WASM mod: {e}"))?;
        if let Some(import) = module.imports().next() {
            return Err(format!(
                "WASM mod forbidden import {}.{}",
                import.module(),
                import.name()
            ));
        }
        let mut runtime = Self {
            engine,
            module,
            state: WasmModState {
                module_sha256: Sha256::digest(bytes).into(),
                lane,
                continuation: 0,
            },
        };
        runtime.instantiate()?;
        Ok(runtime)
    }

    fn instantiate(&mut self) -> Result<(Store<wasmi::StoreLimits>, wasmi::Instance), String> {
        let limits = StoreLimitsBuilder::new()
            .memory_size(64 * 1024)
            .memories(1)
            .tables(0)
            .instances(1)
            .trap_on_grow_failure(true)
            .build();
        let mut store = Store::new(&self.engine, limits);
        store.limiter(|limits| limits);
        store
            .set_fuel(FUEL_PER_TICK)
            .map_err(|e| format!("WASM mod fuel setup: {e}"))?;
        let instance = Linker::new(&self.engine)
            .instantiate_and_start(&mut store, &self.module)
            .map_err(|e| format!("WASM mod instantiation: {e}"))?;
        instance
            .get_typed_func::<(i64, i32, i32), i64>(&store, "tick")
            .map_err(|e| format!("WASM mod requires tick(i64, i32, i32) -> i64: {e}"))?;
        Ok((store, instance))
    }

    fn tick_buffer(&mut self, tick: u64, buffer: &mut f32, buffer_max: f32) -> Result<(), String> {
        let tick = i64::try_from(tick).map_err(|_| "WASM mod tick exceeds i64".to_string())?;
        let milli = f64::from(*buffer) * 1_000.0;
        if !milli.is_finite()
            || !(i32::MIN as f64..=i32::MAX as f64).contains(&milli.round())
            || !buffer_max.is_finite()
            || buffer_max < 0.0
        {
            return Err(format!(
                "WASM mod tick {tick} has invalid {} input",
                self.state.lane.name()
            ));
        }
        let current_milli = milli.round() as i32;
        let (mut store, instance) = self.instantiate()?;
        let func = instance
            .get_typed_func::<(i64, i32, i32), i64>(&store, "tick")
            .expect("guest signature checked at load");
        let packed = func
            .call(&mut store, (tick, current_milli, self.state.continuation))
            .map_err(|e| {
                format!("WASM mod tick {tick} trapped (fuel limit {FUEL_PER_TICK}): {e}")
            })?;
        let delta = packed as i32;
        if !(-MAX_DELTA_MILLI..=MAX_DELTA_MILLI).contains(&delta) {
            return Err(format!(
                "WASM mod tick {tick} requested {} change {delta} milli, limit is +/-{MAX_DELTA_MILLI}",
                self.state.lane.name()
            ));
        }
        self.state.continuation = (packed >> 32) as i32;
        *buffer = (*buffer + delta as f32 / 1_000.0).clamp(0.0, buffer_max);
        Ok(())
    }

    pub fn tick(&mut self, tick: u64, buffer: &mut Biofilter) -> Result<(), String> {
        if self.state.lane != WasmModLane::Biofilter {
            return Err(format!(
                "WASM mod selected {} and cannot access biofilter",
                self.state.lane.name()
            ));
        }
        self.tick_buffer(tick, &mut buffer.buffer, buffer.buffer_max)
    }
}

/// Runs after the ordinary outpost drain and before outcome checks.
pub fn tick_wasm_mod(
    runtime: Option<ResMut<WasmModRuntime>>,
    clock: Res<SimClock>,
    mut thermal: Query<&mut ThermalRegulator, With<Outpost>>,
    mut power: Query<&mut PowerGenerator, With<Outpost>>,
    mut biofilter: Query<&mut Biofilter, With<Outpost>>,
) {
    let Some(mut runtime) = runtime else {
        return;
    };
    let result = match runtime.state.lane {
        WasmModLane::Thermal => {
            let mut buffer = thermal.single_mut().expect("WASM mod requires one outpost");
            let max = buffer.buffer_max;
            runtime.tick_buffer(clock.tick, &mut buffer.buffer, max)
        }
        WasmModLane::Power => {
            let mut buffer = power.single_mut().expect("WASM mod requires one outpost");
            let max = buffer.buffer_max;
            runtime.tick_buffer(clock.tick, &mut buffer.buffer, max)
        }
        WasmModLane::Biofilter => {
            let mut buffer = biofilter
                .single_mut()
                .expect("WASM mod requires one outpost");
            runtime.tick(clock.tick, &mut buffer)
        }
    };
    result.unwrap_or_else(|error| panic!("{error}"));
}

#[cfg(test)]
mod tests {
    use super::*;

    const PULSE: &str = include_str!("../content/biofilter_pulse.wat");

    fn biofilter() -> Biofilter {
        Biofilter {
            health: 100.0,
            drain_rate: 0.0,
            buffer: 10.0,
            buffer_max: 100.0,
        }
    }

    #[test]
    fn guest_changes_only_buffer_and_continuation() {
        let mut guest = WasmModRuntime::new(PULSE.as_bytes()).unwrap();
        let mut buffer = biofilter();
        guest.tick(1, &mut buffer).unwrap();
        assert_eq!(buffer.buffer, 9.0);
        assert_eq!(guest.state.continuation, 1);
        guest.tick(2, &mut buffer).unwrap();
        assert_eq!(buffer.buffer, 8.0);
        assert_eq!(guest.state.continuation, 2);
        assert_eq!(buffer.health, 100.0);
    }

    #[test]
    fn forbidden_import_and_fuel_exhaustion_fail() {
        let import = br#"(module (import "env" "read_world" (func)) (func (export "tick") (param i64 i32 i32) (result i64) (i64.const 0)))"#;
        assert!(
            WasmModRuntime::new(import)
                .err()
                .unwrap()
                .contains("forbidden import env.read_world")
        );
        let loop_guest = br#"(module (func (export "tick") (param i64 i32 i32) (result i64) (loop br 0) (i64.const 0)))"#;
        let mut guest = WasmModRuntime::new(loop_guest).unwrap();
        assert!(
            guest
                .tick(1, &mut biofilter())
                .unwrap_err()
                .contains("fuel")
        );
        let excess =
            br#"(module (func (export "tick") (param i64 i32 i32) (result i64) (i64.const 1001)))"#;
        let mut guest = WasmModRuntime::new(excess).unwrap();
        assert!(
            guest
                .tick(1, &mut biofilter())
                .unwrap_err()
                .contains("limit")
        );
        let mut bad_buffer = biofilter();
        bad_buffer.buffer = f32::INFINITY;
        assert!(
            guest
                .tick(1, &mut bad_buffer)
                .unwrap_err()
                .contains("invalid biofilter")
        );
    }

    #[test]
    fn selected_lane_is_bounded_and_legacy_state_omits_default() {
        #[derive(Serialize)]
        struct PriorState {
            module_sha256: [u8; 32],
            continuation: i32,
        }

        let code = include_str!("../content/thermal_pulse.wat");
        let mut thermal = WasmModRuntime::for_lane(code.as_bytes(), WasmModLane::Thermal).unwrap();
        assert!(
            thermal
                .tick(1, &mut biofilter())
                .unwrap_err()
                .contains("cannot access biofilter")
        );
        assert!(
            WasmModLane::parse("outpost")
                .unwrap_err()
                .contains("must be")
        );
        let state = serde_json::to_value(&thermal.state).unwrap();
        assert_eq!(state["lane"], "thermal");
        let legacy = WasmModRuntime::new(PULSE.as_bytes()).unwrap();
        let state = serde_json::to_value(&legacy.state).unwrap();
        assert!(state.get("lane").is_none());
        let old_bytes = rmp_serde::to_vec_named(&PriorState {
            module_sha256: legacy.state.module_sha256,
            continuation: 7,
        })
        .unwrap();
        let restored: WasmModState = rmp_serde::from_slice(&old_bytes).unwrap();
        assert_eq!(restored.lane, WasmModLane::Biofilter);
        assert_eq!(restored.continuation, 7);
    }
}
