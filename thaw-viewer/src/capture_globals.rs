//! Opt-in paused browser captures pin the shader noise sample, while engine
//! frame counts and both shader time fields retain their ordinary values.

use bevy::prelude::*;
use bevy::reflect::ReflectMut;
use bevy::render::globals::GlobalsBuffer;
use bevy::render::renderer::{RenderDevice, RenderQueue};
use bevy::render::{Extract, ExtractSchedule, Render, RenderApp, RenderSystems};

use crate::playback::Playback;

struct CaptureFrameGlobalsPlugin;

/// Accept only one decoded capture_frame=0 value. Invalid and duplicate
/// values leave the renderer's clock unchanged, even while playback is paused.
pub fn register(app: &mut App, values: &[String]) -> bool {
    if matches!(values, [value] if value == "0") {
        app.add_plugins(CaptureFrameGlobalsPlugin);
        true
    } else {
        false
    }
}

#[derive(Resource, Default)]
struct CaptureFrame {
    paused: bool,
}

impl Plugin for CaptureFrameGlobalsPlugin {
    fn build(&self, app: &mut App) {
        let render = app.get_sub_app_mut(RenderApp).expect("render app");
        render
            .init_resource::<CaptureFrame>()
            .add_systems(ExtractSchedule, extract_pause)
            .add_systems(
                Render,
                pin_globals_buffer
                    .after(RenderSystems::PrepareResources)
                    .before(RenderSystems::PrepareResourcesFlush),
            );
    }
}

fn extract_pause(mut capture: ResMut<CaptureFrame>, playback: Extract<Option<Res<Playback>>>) {
    capture.paused = playback
        .as_ref()
        .is_some_and(|playback| !playback.playing && !playback.following);
}

fn pin_paused_frame(paused: bool, uniform: &mut impl Reflect) -> bool {
    if !paused {
        return false;
    }
    let ReflectMut::Struct(fields) = uniform.reflect_mut() else {
        panic!("shader globals must remain a reflected struct");
    };
    let frame = fields
        .field_mut("frame_count")
        .expect("shader globals must retain frame_count")
        .try_downcast_mut::<u32>()
        .expect("shader globals frame_count must remain u32");
    *frame = 0;
    true
}

fn pin_globals_buffer(
    capture: Res<CaptureFrame>,
    mut globals: ResMut<GlobalsBuffer>,
    device: Res<RenderDevice>,
    queue: Res<RenderQueue>,
) {
    if pin_paused_frame(capture.paused, globals.buffer.get_mut()) {
        globals.buffer.write_buffer(&device, &queue);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use bevy::app::SubApp;
    use bevy::diagnostic::FrameCount;
    use bevy::reflect::structs::Struct;
    use bevy::render::MainWorld;
    use bevy::render::globals::GlobalsUniform;

    fn frame(uniform: &GlobalsUniform) -> u32 {
        *uniform
            .field("frame_count")
            .unwrap()
            .try_downcast_ref::<u32>()
            .unwrap()
    }

    fn uniform_at(value: u32) -> GlobalsUniform {
        let mut uniform = GlobalsUniform::default();
        *uniform
            .field_mut("time")
            .unwrap()
            .try_downcast_mut::<f32>()
            .unwrap() = 12.5;
        *uniform
            .field_mut("delta_time")
            .unwrap()
            .try_downcast_mut::<f32>()
            .unwrap() = 0.02;
        *uniform
            .field_mut("frame_count")
            .unwrap()
            .try_downcast_mut::<u32>()
            .unwrap() = value;
        uniform
    }

    fn assert_unchanged_uniform(render: &World) {
        let mut uniform = uniform_at(1047);
        assert!(!pin_paused_frame(
            render.resource::<CaptureFrame>().paused,
            &mut uniform
        ));
        assert_eq!(frame(&uniform), 1047);
        assert_eq!(
            uniform.field("time").unwrap().try_downcast_ref::<f32>(),
            Some(&12.5)
        );
        assert_eq!(
            uniform
                .field("delta_time")
                .unwrap()
                .try_downcast_ref::<f32>(),
            Some(&0.02)
        );
        assert_eq!(render.resource::<FrameCount>().0, 1047);
        assert_eq!(
            render.resource::<MainWorld>().resource::<FrameCount>().0,
            123
        );
    }

    #[test]
    fn absent_invalid_and_duplicate_capture_queries_do_not_install_a_pin() {
        for values in [
            vec![],
            vec![""],
            vec!["1"],
            vec!["00"],
            vec!["false"],
            vec!["0", "0"],
            vec!["0", "1"],
            vec!["1", "0"],
        ] {
            let mut app = App::new();
            let mut render = SubApp::new();
            render.init_schedule(Render);
            render.insert_resource(FrameCount(1047));
            let mut globals = GlobalsBuffer::default();
            *globals.buffer.get_mut() = uniform_at(1047);
            render.insert_resource(globals);
            app.insert_resource(FrameCount(123));
            app.insert_resource(Playback {
                tick: 2000.0,
                playing: false,
                speed_idx: 0,
                following: false,
            });
            app.insert_sub_app(RenderApp, render);
            let values: Vec<String> = values.into_iter().map(str::to_owned).collect();
            assert!(!register(&mut app, &values));
            let render = app.sub_app_mut(RenderApp).world_mut();
            render.run_schedule(Render);
            assert!(!render.contains_resource::<CaptureFrame>());
            assert_eq!(frame(render.resource::<GlobalsBuffer>().buffer.get()), 1047);
            assert_eq!(render.resource::<FrameCount>().0, 1047);
            assert_eq!(app.world().resource::<FrameCount>().0, 123);
        }
    }

    #[test]
    fn extraction_handles_loading_pause_resume_and_unload() {
        let mut app = App::new();
        app.insert_sub_app(RenderApp, SubApp::new());
        assert!(register(&mut app, &["0".to_owned()]));
        let render = app.sub_app_mut(RenderApp).world_mut();
        render.insert_resource(MainWorld::default());
        render.insert_resource(FrameCount(1047));
        render
            .resource_mut::<MainWorld>()
            .insert_resource(FrameCount(123));
        assert_unchanged_uniform(render);
        render.run_schedule(ExtractSchedule);
        assert!(!render.resource::<CaptureFrame>().paused);
        assert_unchanged_uniform(render);
        render
            .resource_mut::<MainWorld>()
            .insert_resource(Playback {
                tick: 2000.0,
                playing: false,
                speed_idx: 0,
                following: false,
            });
        render.run_schedule(ExtractSchedule);
        assert!(render.resource::<CaptureFrame>().paused);
        let mut uniform = uniform_at(1047);
        assert!(pin_paused_frame(
            render.resource::<CaptureFrame>().paused,
            &mut uniform
        ));
        assert_eq!(frame(&uniform), 0);
        assert_eq!(render.resource::<FrameCount>().0, 1047);
        assert_eq!(
            render.resource::<MainWorld>().resource::<FrameCount>().0,
            123
        );
        render
            .resource_mut::<MainWorld>()
            .resource_mut::<Playback>()
            .playing = true;
        render.run_schedule(ExtractSchedule);
        assert!(!render.resource::<CaptureFrame>().paused);
        assert_unchanged_uniform(render);
        render
            .resource_mut::<MainWorld>()
            .remove_resource::<Playback>();
        render.run_schedule(ExtractSchedule);
        assert!(!render.resource::<CaptureFrame>().paused);
        assert_unchanged_uniform(render);
    }

    #[test]
    fn advancing_live_following_never_pins_the_shader_frame() {
        use crate::replay::{Replay, ReplayRes, SAMPLE_REPLAY};
        use bevy::ecs::system::RunSystemOnce;
        use std::time::Duration;

        let mut app = App::new();
        app.insert_sub_app(RenderApp, SubApp::new());
        assert!(register(&mut app, &["0".to_owned()]));
        let render = app.sub_app_mut(RenderApp).world_mut();
        render.insert_resource(MainWorld::default());
        render.insert_resource(FrameCount(1047));
        let mut replay = Replay::from_json(SAMPLE_REPLAY).unwrap();
        replay.live = true;
        let first = replay.first_tick();
        let mut time = Time::<()>::default();
        time.advance_by(Duration::from_millis(100));
        {
            let mut main = render.resource_mut::<MainWorld>();
            main.insert_resource(FrameCount(123));
            main.insert_resource(ReplayRes(replay));
            main.insert_resource(time);
        }

        // Exercise the real advancing clock and pause extraction in sequence,
        // including a capture pause resumed by following the live stream.
        for (playing, following) in [
            (false, false),
            (false, true),
            (true, false),
            (true, true),
            (false, false),
            (false, true),
        ] {
            {
                let mut main = render.resource_mut::<MainWorld>();
                main.insert_resource(Playback {
                    tick: first,
                    playing,
                    speed_idx: 0,
                    following,
                });
                main.run_system_once(crate::playback::advance).unwrap();
                let advanced = main.resource::<Playback>().tick;
                if playing || following {
                    assert!(advanced > first, "active clock must advance");
                } else {
                    assert_eq!(advanced, first, "paused clock must stay still");
                }
            }
            render.run_schedule(ExtractSchedule);
            if playing || following {
                assert_unchanged_uniform(render);
            } else {
                let mut uniform = uniform_at(1047);
                assert!(pin_paused_frame(
                    render.resource::<CaptureFrame>().paused,
                    &mut uniform
                ));
                assert_eq!(frame(&uniform), 0);
            }
        }
    }

    #[test]
    fn paused_shader_globals_preserve_time_and_engine_age() {
        let engine_frame = FrameCount(1047);
        let mut uniform = GlobalsUniform::default();
        *uniform
            .field_mut("time")
            .unwrap()
            .try_downcast_mut::<f32>()
            .unwrap() = 12.5;
        *uniform
            .field_mut("delta_time")
            .unwrap()
            .try_downcast_mut::<f32>()
            .unwrap() = 0.02;
        *uniform
            .field_mut("frame_count")
            .unwrap()
            .try_downcast_mut::<u32>()
            .unwrap() = engine_frame.0;
        assert!(pin_paused_frame(true, &mut uniform));
        assert_eq!(
            uniform
                .field("frame_count")
                .unwrap()
                .try_downcast_ref::<u32>(),
            Some(&0)
        );
        assert_eq!(
            uniform.field("time").unwrap().try_downcast_ref::<f32>(),
            Some(&12.5)
        );
        assert_eq!(
            uniform
                .field("delta_time")
                .unwrap()
                .try_downcast_ref::<f32>(),
            Some(&0.02)
        );
        assert_eq!(engine_frame.0, 1047);
    }

    #[test]
    fn resumed_playback_keeps_shader_frame() {
        let mut uniform = GlobalsUniform::default();
        *uniform
            .field_mut("frame_count")
            .unwrap()
            .try_downcast_mut::<u32>()
            .unwrap() = 17;
        assert!(!pin_paused_frame(false, &mut uniform));
        assert_eq!(
            uniform
                .field("frame_count")
                .unwrap()
                .try_downcast_ref::<u32>(),
            Some(&17)
        );
    }

    #[test]
    #[should_panic(expected = "must retain frame_count")]
    fn missing_shader_field_fails_closed() {
        #[derive(Reflect)]
        struct Missing {
            time: f32,
        }
        pin_paused_frame(true, &mut Missing { time: 1.0 });
    }

    #[test]
    #[should_panic(expected = "must remain u32")]
    fn changed_shader_field_type_fails_closed() {
        #[derive(Reflect)]
        struct Changed {
            frame_count: f32,
        }
        pin_paused_frame(true, &mut Changed { frame_count: 17.0 });
    }
}
