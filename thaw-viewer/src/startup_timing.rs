//! Optional browser initialization measurements, separate from readiness.
//! Nested constructor records and the whole render set must not be added.

use bevy::prelude::*;

pub(crate) fn install(app: &mut App, enabled: bool) {
    #[cfg(target_arch = "wasm32")]
    if enabled {
        browser::install(app);
    }
    #[cfg(not(target_arch = "wasm32"))]
    let _ = (app, enabled);
}

#[cfg(any(target_arch = "wasm32", test))]
mod measurement {
    use serde::Serialize;

    const MAX_FRAMES: u8 = 8;
    const MAX_RECORDS: u8 = 24;

    #[derive(Clone, Copy, PartialEq, Eq, Serialize)]
    #[serde(rename_all = "snake_case")]
    pub(super) enum Phase {
        SpawnWorld,
        PrimaryTerrain,
        RenderStage,
    }

    impl TryFrom<u8> for Phase {
        type Error = ();

        fn try_from(value: u8) -> Result<Self, Self::Error> {
            match value {
                0 => Ok(Self::SpawnWorld),
                1 => Ok(Self::PrimaryTerrain),
                2 => Ok(Self::RenderStage),
                _ => Err(()),
            }
        }
    }

    #[derive(Clone, Copy)]
    pub(super) struct Open {
        phase: Phase,
        frame: u8,
        generation: u64,
        token: u8,
        start_ms: f64,
    }

    #[derive(Serialize)]
    pub(super) struct Record {
        schema: u8,
        phase: Phase,
        frame: u8,
        generation: u64,
        start_ms: f64,
        elapsed_ms: f64,
    }

    pub(super) struct Probe {
        enabled: bool,
        frame: u8,
        generation: u64,
        last_ms: Option<f64>,
        next_token: u8,
        records: u8,
        open: [Option<Open>; 3],
    }

    impl Probe {
        pub(super) const fn new(enabled: bool) -> Self {
            Self {
                enabled,
                frame: 0,
                generation: 0,
                last_ms: None,
                next_token: 0,
                records: 0,
                open: [None; 3],
            }
        }

        pub(super) fn can_begin(&self, phase: Phase) -> bool {
            self.enabled
                && self.frame <= MAX_FRAMES
                && self.records < MAX_RECORDS
                && (self.frame != 0 || phase == Phase::SpawnWorld)
        }

        pub(super) fn generation(&self) -> u64 {
            self.generation
        }

        fn clock(&mut self, now_ms: Option<f64>) -> Option<f64> {
            let valid = now_ms.filter(|now| {
                now.is_finite() && *now >= 0.0 && self.last_ms.is_none_or(|last| *now >= last)
            });
            if valid.is_none() {
                // Measurement failure must not alter the player's world or waits.
                self.enabled = false;
                self.open = [None; 3];
            }
            self.last_ms = valid;
            valid
        }

        pub(super) fn begin(
            &mut self,
            phase: Phase,
            generation: u64,
            now_ms: Option<f64>,
        ) -> Option<Open> {
            if !self.can_begin(phase) {
                return None;
            }
            let index = phase as usize;
            if self.open[index].is_some()
                || (phase == Phase::PrimaryTerrain
                    && self.open[Phase::SpawnWorld as usize].is_none())
                || (self.frame != 0 && generation != self.generation)
                || self.next_token == MAX_RECORDS
            {
                self.enabled = false;
                self.open = [None; 3];
                return None;
            }
            let start_ms = self.clock(now_ms)?;
            if self.frame == 0 {
                // Waiting/title frames do not consume initialization observation.
                self.frame = 1;
                self.generation = generation;
            }
            self.next_token += 1;
            let open = Open {
                phase,
                frame: self.frame,
                generation,
                token: self.next_token,
                start_ms,
            };
            self.open[index] = Some(open);
            Some(open)
        }

        pub(super) fn finish(&mut self, open: Open, now_ms: Option<f64>) -> Option<Record> {
            if !self.enabled
                || self.open[open.phase as usize].is_none_or(|current| current.token != open.token)
            {
                return None;
            }
            let now = self.clock(now_ms)?;
            let elapsed_ms = now - open.start_ms;
            if !elapsed_ms.is_finite() {
                self.enabled = false;
                self.open = [None; 3];
                return None;
            }
            self.open[open.phase as usize] = None;
            self.records += 1;
            if open.phase == Phase::RenderStage {
                self.frame += 1;
                if self.frame > MAX_FRAMES {
                    self.enabled = false;
                    self.open = [None; 3];
                }
            }
            Some(Record {
                schema: 1,
                phase: open.phase,
                frame: open.frame,
                generation: open.generation,
                start_ms: open.start_ms,
                elapsed_ms,
            })
        }
    }
}

#[cfg(any(target_arch = "wasm32", test))]
fn bracket_render_set<M1, M2>(
    render: &mut bevy::app::SubApp,
    begin: impl IntoScheduleConfigs<bevy::ecs::system::ScheduleSystem, M1>,
    finish: impl IntoScheduleConfigs<bevy::ecs::system::ScheduleSystem, M2>,
) {
    use bevy::render::{Render, RenderSystems};
    render.add_systems(
        Render,
        (
            begin.before(RenderSystems::Render),
            finish.after(RenderSystems::Render),
        ),
    );
}

#[cfg(target_arch = "wasm32")]
mod browser {
    use super::measurement::{Open, Phase, Probe};
    use bevy::prelude::*;
    use std::cell::RefCell;

    thread_local! {
        static PROBE: RefCell<Probe> = const { RefCell::new(Probe::new(false)) };
    }

    pub(super) fn install(app: &mut App) {
        let Some(render) = app.get_sub_app_mut(bevy::render::RenderApp) else {
            return;
        };
        PROBE.with(|probe| *probe.borrow_mut() = Probe::new(true));
        render.init_resource::<RenderScope>();
        super::bracket_render_set(render, begin_render, finish_render);
    }

    fn now_ms() -> Option<f64> {
        web_sys::window()?.performance().map(|clock| clock.now())
    }

    pub(crate) struct Scope(Open);

    impl Scope {
        fn begin(phase: Phase, generation: u64) -> Option<Self> {
            PROBE.with(|probe| {
                let mut probe = probe.borrow_mut();
                if !probe.can_begin(phase) {
                    return None;
                }
                probe.begin(phase, generation, now_ms()).map(Self)
            })
        }

        pub(crate) fn world(generation: u64) -> Option<Self> {
            Self::begin(Phase::SpawnWorld, generation)
        }

        pub(crate) fn terrain(generation: u64) -> Option<Self> {
            Self::begin(Phase::PrimaryTerrain, generation)
        }
    }

    impl Drop for Scope {
        fn drop(&mut self) {
            let record = PROBE.with(|probe| probe.borrow_mut().finish(self.0, now_ms()));
            if let Some(record) = record {
                // The typed schema contains only fixed phase names and numbers.
                if let Ok(json) = serde_json::to_string(&record) {
                    web_sys::console::info_1(&format!("THAW_STARTUP_TIMING {json}").into());
                }
            }
        }
    }

    #[derive(Default, Resource)]
    struct RenderScope(Option<Scope>);

    fn begin_render(mut scope: ResMut<RenderScope>) {
        let generation = PROBE.with(|probe| probe.borrow().generation());
        scope.0 = Scope::begin(Phase::RenderStage, generation);
    }

    fn finish_render(mut scope: ResMut<RenderScope>) {
        drop(scope.0.take());
    }
}

#[cfg(target_arch = "wasm32")]
pub(crate) use browser::Scope;

#[cfg(test)]
mod tests {
    use super::measurement::{Phase, Probe};
    use super::*;

    #[test]
    fn native_install_does_not_create_a_renderer() {
        let mut app = App::new();
        install(&mut app, true);
        assert!(app.get_sub_app(bevy::render::RenderApp).is_none());
    }

    #[test]
    fn opt_out_and_waiting_frames_cannot_emit_measurements() {
        let mut disabled = Probe::new(false);
        assert!(!disabled.can_begin(Phase::SpawnWorld));
        assert!(disabled.begin(Phase::SpawnWorld, 7, Some(1.0)).is_none());
        let mut enabled = Probe::new(true);
        for _ in 0..100 {
            assert!(!enabled.can_begin(Phase::RenderStage));
            assert!(enabled.begin(Phase::RenderStage, 7, Some(1.0)).is_none());
        }
        assert!(enabled.begin(Phase::SpawnWorld, 7, Some(2.0)).is_some());
    }

    #[test]
    fn nested_constructor_records_keep_their_own_fixed_schema() {
        let mut probe = Probe::new(true);
        let world = probe.begin(Phase::SpawnWorld, 7, Some(100.0)).unwrap();
        let terrain = probe.begin(Phase::PrimaryTerrain, 7, Some(102.0)).unwrap();
        let inner = probe.finish(terrain, Some(106.0)).unwrap();
        let outer = probe.finish(world, Some(110.0)).unwrap();
        assert_eq!(
            serde_json::to_value(inner).unwrap(),
            serde_json::json!({"schema":1,"phase":"primary_terrain","frame":1,
                               "generation":7,"start_ms":102.0,"elapsed_ms":4.0})
        );
        assert_eq!(
            serde_json::to_value(outer).unwrap(),
            serde_json::json!({"schema":1,"phase":"spawn_world","frame":1,
                               "generation":7,"start_ms":100.0,"elapsed_ms":10.0})
        );
    }

    #[test]
    fn invalid_or_backwards_clocks_stop_only_observation() {
        for invalid in [None, Some(-1.0), Some(f64::NAN), Some(f64::INFINITY)] {
            let mut probe = Probe::new(true);
            assert!(probe.begin(Phase::SpawnWorld, 7, invalid).is_none());
            assert!(!probe.can_begin(Phase::SpawnWorld));
        }
        let mut probe = Probe::new(true);
        let world = probe.begin(Phase::SpawnWorld, 7, Some(10.0)).unwrap();
        assert!(probe.finish(world, Some(9.0)).is_none());
        assert!(!probe.can_begin(Phase::SpawnWorld));
        assert!(probe.finish(world, Some(11.0)).is_none());
    }

    #[test]
    fn unknown_phases_and_inconsistent_scope_ownership_are_refused() {
        assert!(Phase::try_from(3).is_err());
        assert!(Phase::try_from(255).is_err());
        let mut probe = Probe::new(true);
        let world = probe.begin(Phase::SpawnWorld, 7, Some(1.0)).unwrap();
        assert!(probe.begin(Phase::PrimaryTerrain, 8, Some(2.0)).is_none());
        assert!(probe.finish(world, Some(3.0)).is_none());
        let mut probe = Probe::new(true);
        let _world = probe.begin(Phase::SpawnWorld, 7, Some(1.0)).unwrap();
        assert!(probe.begin(Phase::SpawnWorld, 7, Some(2.0)).is_none());
        assert!(!probe.can_begin(Phase::RenderStage));
    }

    #[test]
    fn only_eight_initialization_frames_are_observed() {
        let mut probe = Probe::new(true);
        let world = probe.begin(Phase::SpawnWorld, 7, Some(0.0)).unwrap();
        assert!(probe.finish(world, Some(1.0)).is_some());
        assert_eq!(probe.generation(), 7);
        for frame in 1..=8 {
            let render = probe
                .begin(Phase::RenderStage, 7, Some(frame as f64 * 2.0))
                .unwrap();
            let row = serde_json::to_value(
                probe
                    .finish(render, Some(frame as f64 * 2.0 + 1.0))
                    .unwrap(),
            )
            .unwrap();
            assert_eq!(row["frame"], frame);
            assert_eq!(row["phase"], "render_stage");
        }
        assert!(!probe.can_begin(Phase::RenderStage));
        assert!(probe.begin(Phase::SpawnWorld, 7, Some(100.0)).is_none());
    }

    #[test]
    fn repeated_constructor_entries_have_a_finite_record_cap() {
        let mut probe = Probe::new(true);
        for entry in 0..24 {
            let open = probe
                .begin(Phase::SpawnWorld, 7, Some(entry as f64 * 2.0))
                .unwrap();
            assert!(probe.finish(open, Some(entry as f64 * 2.0 + 1.0)).is_some());
        }
        assert!(!probe.can_begin(Phase::SpawnWorld));
        assert!(probe.begin(Phase::SpawnWorld, 7, Some(100.0)).is_none());
    }

    #[test]
    fn render_markers_bracket_the_existing_render_set_without_reordering_it() {
        use bevy::app::SubApp;
        use bevy::render::{Render, RenderSystems};
        #[derive(Default, Resource)]
        struct Order(Vec<u8>);
        fn begin(mut order: ResMut<Order>) {
            order.0.push(1);
        }
        fn pipeline(mut order: ResMut<Order>) {
            order.0.push(2);
        }
        fn draw(mut order: ResMut<Order>) {
            order.0.push(3);
        }
        fn finish(mut order: ResMut<Order>) {
            order.0.push(4);
        }
        let mut render = SubApp::new();
        render.init_resource::<Order>();
        render.add_systems(
            Render,
            (pipeline, draw).chain().in_set(RenderSystems::Render),
        );
        super::bracket_render_set(&mut render, begin, finish);
        render.world_mut().run_schedule(Render);
        assert_eq!(render.world().resource::<Order>().0, [1, 2, 3, 4]);
    }
}
