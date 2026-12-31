//! What is drawn of the boots: the real suits, clips and pose systems run
//! over recorded play, and each boot is read back where its bone put it and
//! held against the drawn ground.

use std::time::{Duration, Instant};

use bevy::ecs::system::RunSystemOnce;
use bevy::prelude::*;

use super::{BALL, Stance, TOUCH};
use crate::art::iso_world::{self, IsoAgent, RigAnimation, SCIENTIST_SHELL_SCALE};
use crate::replay::{Replay, ReplayRes};

/// Every app loads on the one loader pool, which has a single thread on a small
/// machine. Crews loading together starve each other past the deadline.
static LOADING: std::sync::Mutex<()> = std::sync::Mutex::new(());

/// The viewer's own suits, posed on the processor, with no renderer.
fn crew(replay: Replay) -> App {
    let _turn = LOADING.lock().unwrap_or_else(|failed| failed.into_inner());
    crate::palette::set_isometric(true);
    crate::asset_source::init();
    let mut app = App::new();
    app.add_plugins((
        MinimalPlugins,
        AssetPlugin::default(),
        bevy::state::app::StatesPlugin,
        bevy::world_serialization::WorldSerializationPlugin,
        bevy::transform::TransformPlugin,
        bevy::image::ImagePlugin::default(),
        bevy::mesh::MeshPlugin,
        bevy::gltf::GltfPlugin::default(),
        bevy::camera::visibility::VisibilityPlugin,
        bevy::animation::AnimationPlugin,
    ))
    .insert_state(crate::live::ViewState::Ready)
    .init_asset::<bevy::shader::Shader>()
    .add_plugins(bevy::pbr::PbrPlugin::default())
    .init_asset::<StandardMaterial>()
    .init_asset::<AnimationClip>()
    .init_asset::<AnimationGraph>()
    .init_asset::<crate::art::iso_thermal_material::ThermalTerrainMaterial>()
    .init_resource::<crate::art::iso_horizon::RingCache>()
    .init_resource::<crate::art::beasts::FaunaHistory>()
    .init_resource::<crate::art::fauna_footprint::Footprints>()
    .insert_resource(crate::focus::Focus::Scientist(0))
    .insert_resource(crate::overlay_fog::FogView::default())
    .insert_resource(crate::look::parse(crate::look::EMBEDDED, "full").unwrap())
    .insert_resource(bevy::time::TimeUpdateStrategy::ManualDuration(
        Duration::ZERO,
    ))
    .insert_resource(crate::playback::Playback {
        tick: replay.frames[0].tick as f32,
        playing: false,
        speed_idx: 0,
        following: false,
    })
    .insert_resource(ReplayRes(replay));
    crate::asset_source::register_art(&mut app, None);
    crate::fx::add_pose_fixture_systems(&mut app);
    app.add_systems(
        Update,
        (
            iso_world::update_world,
            crate::art::scientist_clips::build_resting_clips,
            iso_world::update_rig_animations,
            iso_world::mount_cargo_on_spine,
        )
            .chain(),
    );
    app.finish();
    app.cleanup();
    let world = app.world_mut();
    world
        .run_system_once(crate::art::locomotion::register)
        .unwrap();
    world.run_system_once(iso_world::spawn_world).unwrap();
    let deadline = Instant::now() + Duration::from_secs(120);
    let mut ready = 0;
    while ready < 25 {
        app.update();
        let world = app.world_mut();
        let suits = world.query::<&IsoAgent>().iter(world).count();
        let stances = world.query::<&Stance>().iter(world).count();
        let handles: Vec<_> = world
            .query::<&RigAnimation>()
            .iter(world)
            .flat_map(|rig| crate::art::scientist_clips::Clip::ALL.map(|c| rig.clip(c).clone()))
            .collect();
        let server = world.resource::<AssetServer>().clone();
        let whole = world
            .query::<&bevy::world_serialization::WorldAssetRoot>()
            .iter(world)
            .all(|root| server.is_loaded_with_dependencies(root.id()));
        let clips = world.resource::<Assets<AnimationClip>>();
        let loaded = whole && !handles.is_empty() && handles.iter().all(|c| clips.contains(c));
        ready = if suits > 0 && suits == stances && loaded {
            ready + 1
        } else {
            0
        };
        assert!(
            Instant::now() < deadline,
            "the suits did not load: {suits} suits, {stances} with legs, clips {loaded}"
        );
        std::thread::sleep(Duration::from_millis(5));
    }
    app
}

/// One drawn boot.
#[derive(Clone, Copy, Debug)]
struct Boot {
    /// Its touching points in the world.
    points: [Vec3; TOUCH.len()],
    ball: Vec3,
    /// How far its lowest point is over the ground there, in suit meters.
    clear: f32,
    scale: f32,
}

impl Boot {
    /// How far over the ground the point nearest it went since `was`, in suit
    /// meters.
    fn lowest_went(&self, was: &Boot) -> f32 {
        self.points
            .iter()
            .zip(&was.points)
            .map(|(a, b)| a.xz().distance(b.xz()))
            .fold(f32::INFINITY, f32::min)
            / self.scale
    }
}

/// Every suit's drawn root and boots at `tick`, by scientist.
fn drawn(app: &mut App, tick: f32) -> Vec<(usize, Vec2, [Boot; 2])> {
    app.world_mut()
        .resource_mut::<crate::playback::Playback>()
        .tick = tick;
    // The first pass sets the pose and the second poses the bones with it.
    app.update();
    app.update();
    let world = app.world_mut();
    let suits: Vec<(usize, GlobalTransform, Stance)> = world
        .query::<(&IsoAgent, &GlobalTransform, &Stance)>()
        .iter(world)
        .map(|(a, at, s)| (a.index(), *at, *s))
        .collect();
    let replay = world.resource::<ReplayRes>();
    let fog = world.resource::<crate::overlay_fog::FogView>();
    let known = crate::art::presentation::known_resource_regions(replay, fog);
    let ground = |p: Vec3| crate::art::iso_surface::visible_ground_height(p.xz(), &known, replay);
    let mut out: Vec<_> = suits
        .iter()
        .map(|(agent, root, stance)| {
            let scale = root.scale().x * SCIENTIST_SHELL_SCALE;
            let boots = [0, 1].map(|f| {
                let bone = world
                    .get::<GlobalTransform>(stance.legs[f][2])
                    .unwrap()
                    .to_scale_rotation_translation();
                let side = Vec3::new(if f == 0 { 1.0 } else { -1.0 }, 1.0, 1.0);
                let place = |p: Vec3| bone.2 + bone.1 * (p * side) * scale;
                let points = TOUCH.map(place);
                Boot {
                    points,
                    ball: place(BALL),
                    clear: points
                        .iter()
                        .map(|p| (p.y - ground(*p)) / scale)
                        .fold(f32::INFINITY, f32::min),
                    scale,
                }
            });
            (*agent, root.translation().xz(), boots)
        })
        .collect();
    out.sort_by_key(|s| s.0);
    out
}

/// Two recorded stretches of play: one scientist walks out over broken
/// ground, kneels to dig, sets off again and arrives; two stand off a stalker
/// together and walk out side by side.
fn stretches() -> [(&'static str, Replay, std::ops::Range<f32>); 2] {
    let load = |bytes: &[u8]| crate::adapter::replay_from_recording(bytes).unwrap();
    [
        (
            "work",
            load(include_bytes!(
                "../../tests/station_fixtures/ice_work_history.thawrec"
            )),
            20.0..230.0,
        ),
        (
            "repel",
            load(include_bytes!("../../tests/art_fixtures/art_repel.thawrec")),
            100.0..300.0,
        ),
    ]
}

/// What is wrong with the drawn boots over a stretch of play.
#[derive(Debug, Default)]
struct Faults {
    /// The furthest any boot was through the ground, in suit meters.
    sunk: f32,
    /// The ground boots covered while they stood on it, in suit meters.
    slid: f32,
    /// The longest a suit had both boots in the air, in ticks.
    hung: f32,
}

const STEP: f32 = 0.5;

fn faults(app: &mut App, ticks: std::ops::Range<f32>) -> Faults {
    let mut worst = Faults::default();
    let mut before = drawn(app, ticks.start);
    let mut air = [0.0; 16];
    let mut tick = ticks.start;
    while tick < ticks.end {
        tick += STEP;
        let now = drawn(app, tick);
        assert_eq!(now.len(), before.len());
        for ((agent, _, boots), (_, _, were)) in now.iter().zip(&before) {
            for (boot, was) in boots.iter().zip(were) {
                worst.sunk = worst.sunk.max(-boot.clear);
                // On the ground in both, by its lowest point.
                if boot.clear < 0.004 && was.clear < 0.004 {
                    worst.slid += boot.lowest_went(was);
                }
            }
            let high = boots.iter().all(|b| b.clear > 0.03);
            air[*agent] = if high { air[*agent] + STEP } else { 0.0 };
            worst.hung = worst.hung.max(air[*agent]);
        }
        before = now;
    }
    worst
}

/// Boots stand on the drawn ground, neither through it nor over it, and a
/// boot that carries weight stays where it came down: through walks, runs,
/// turns, the kneel, setting off from it, and stops.
#[test]
fn boots_hold_the_drawn_ground() {
    for (name, replay, ticks) in stretches() {
        let mut app = crew(replay);
        let drawn = faults(&mut app, ticks.clone());
        assert!(drawn.sunk < 0.01, "{name}: {drawn:?}");
        assert!(drawn.slid < 0.8, "{name}: {drawn:?}");
        assert!(drawn.hung < 6.0, "{name}: {drawn:?}");
        // The clips alone, which this measure has to find wanting.
        app.insert_resource(super::super::ClipsOnly);
        let clips = faults(&mut app, ticks);
        assert!(clips.sunk > 0.05, "{name}: {clips:?}");
        assert!(clips.slid > 3.0, "{name}: {clips:?}");
        println!("{name}: {drawn:?} against {clips:?}");
    }
}

/// A pose belongs to its tick: a jump there draws what playing up to it drew.
#[test]
fn a_jump_draws_the_boots_playing_there_drew() {
    let (_, replay, _) = stretches().into_iter().next().unwrap();
    let mut app = crew(replay);
    let played: Vec<_> = (0..200)
        .map(|i| 60.0 + i as f32)
        .map(|t| (t, drawn(&mut app, t)))
        .collect();
    for (t, was) in played.iter().rev().step_by(7) {
        let now = drawn(&mut app, *t);
        for (a, b) in now.iter().zip(was) {
            for f in 0..2 {
                let apart = a.2[f].ball.distance(b.2[f].ball);
                assert!(apart < 0.02, "tick {t}: {apart}");
            }
        }
    }
}

/// The feet the steps are planned with are the feet the clips have.
#[test]
fn the_tables_match_the_clips() {
    let mut seen = std::collections::HashSet::new();
    for (_, replay, ticks) in stretches() {
        let mut app = crew(replay);
        app.insert_resource(super::super::ClipsOnly);
        table_errors(&mut app, ticks, &mut seen);
    }
    for clip in ["Run", "Idle", "Punch", "KneelDown", "Interact"] {
        assert!(seen.contains(clip), "{clip} of {seen:?}");
    }
}

fn table_errors(
    app: &mut App,
    ticks: std::ops::Range<f32>,
    seen: &mut std::collections::HashSet<String>,
) {
    let mut tick = ticks.start;
    while tick < ticks.end {
        tick += STEP;
        drawn(app, tick);
        let world = app.world_mut();
        let suits: Vec<(usize, Stance)> = world
            .query::<(&IsoAgent, &Stance)>()
            .iter(world)
            .map(|(a, s)| (a.index(), *s))
            .collect();
        let (agent, stance) = *suits.iter().find(|s| s.0 == 0).unwrap();
        let (layers, feet) = planned(world, agent, tick);
        let [only] = &layers[..] else { continue };
        seen.insert(format!("{only:?}"));
        let shell = *world.get::<GlobalTransform>(stance.shell).unwrap();
        for f in 0..2 {
            let bone = world
                .get::<GlobalTransform>(stance.legs[f][2])
                .unwrap()
                .reparented_to(&shell);
            let side = Vec3::new(if f == 0 { 1.0 } else { -1.0 }, 1.0, 1.0);
            // The rig's own unit is a hundredth of the suit's meter.
            let turn = bone.rotation;
            let ball = bone.translation + turn * (BALL * side);
            let table = feet[f].clip;
            let off = Vec2::new(ball.x, ball.z).distance(table);
            // The swing is the clip's own; the table only plans the stance.
            if feet[f].down < 1.0 {
                continue;
            }
            assert!(off < 0.09, "tick {tick} {only:?} foot {f}: {ball} {table}");
        }
    }
}

/// The clips at `tick` and where the planner takes them to want the feet.
fn planned(
    world: &mut World,
    agent: usize,
    tick: f32,
) -> (Vec<crate::art::scientist_clips::Clip>, [super::Want; 2]) {
    let clips = world.resource::<Assets<AnimationClip>>();
    let mut durations = [1.0; crate::art::scientist_clips::Clip::ALL.len()];
    let mut rigs = world.try_query::<&RigAnimation>().unwrap();
    let rig = rigs.iter(world).next().unwrap();
    for c in crate::art::scientist_clips::Clip::ALL {
        durations[c.index()] = clips.get(rig.clip(c)).unwrap().duration();
    }
    let replay = world.resource::<ReplayRes>();
    let fog = crate::overlay_fog::FogView::default();
    let mut memo = super::Bodies::default();
    memo.sync(replay, &fog, 0.5);
    let view = super::View {
        fog: &fog,
        ego: crate::ego::EgoInputs {
            fog: Some(&fog),
            anchors: None,
        },
        ahead: true,
        durations,
    };
    let body = super::body_at(replay, &view, &mut memo.clips, agent, tick).unwrap();
    let layers = crate::art::iso_world::rig_layers(replay, tick, agent, true, &mut memo.clips);
    let layers = layers
        .iter()
        .filter(|l| l.weight > 1e-3)
        .map(|l| l.clip)
        .collect();
    (layers, body.feet)
}

/// By a loaded station a suit is drawn on its own eased way round the
/// modules, well off the recording. It faces that way, and its legs go for
/// as long as it does.
#[test]
fn a_suit_faces_and_strides_along_its_drawn_way() {
    use crate::art::station_layout::tests as station;
    let (_, replay, _) = stretches().into_iter().next().unwrap();
    let mut app = station::rear_candidate_app_with_replay(ReplayRes(replay));
    station::wait(&mut app);
    let replay = app.world().resource::<ReplayRes>();
    let fog = crate::overlay_fog::FogView::default();
    let mut memo = super::Bodies::default();
    memo.sync(replay, &fog, 0.5);
    let view = super::View {
        fog: &fog,
        ego: crate::ego::EgoInputs {
            fog: Some(&fog),
            anchors: None,
        },
        ahead: true,
        durations: [1.0; crate::art::scientist_clips::Clip::ALL.len()],
    };
    let mut at = |t: f32| super::body_at(replay, &view, &mut memo.clips, 0, t).unwrap();
    let mut running = 0;
    for i in 0..260 {
        let tick = 125.0 + i as f32 * 0.5;
        let (before, now, after) = (at(tick - 3.0), at(tick), at(tick + 3.0));
        let (came, goes) = (now.at - before.at, after.at - now.at);
        // Six world units in a twentieth of a second: a run, on a straight.
        if came.length() < 6.0 || goes.length() < 6.0 || came.angle_to(goes).abs() > 0.3 {
            continue;
        }
        running += 1;
        let facing = Vec2::from_angle(std::f32::consts::FRAC_PI_2 - now.facing);
        let off = facing.angle_to(came + goes).abs();
        assert!(off < 1.0, "tick {tick}: faces {off} from its way");
        assert!(now.gait > 0.5, "tick {tick}: glides, {}", now.gait);
    }
    assert!(running > 40, "{running}");
}

/// The recording leaves a dig in one tick. The suit gets up off its knee
/// where it knelt, and only then travels.
#[test]
fn a_kneeling_suit_gets_up_before_it_travels() {
    let (_, replay, _) = stretches().into_iter().next().unwrap();
    let fog = crate::overlay_fog::FogView::default();
    let mut memo = super::Bodies::default();
    memo.sync(&replay, &fog, 0.5);
    let view = super::View {
        fog: &fog,
        ego: crate::ego::EgoInputs {
            fog: Some(&fog),
            anchors: None,
        },
        ahead: true,
        durations: [1.0; crate::art::scientist_clips::Clip::ALL.len()],
    };
    let mut at = |t: f32| super::body_at(&replay, &view, &mut memo.clips, 0, t).unwrap();
    // It digs from tick 77 and walks on from 123.
    let dug = at(118.0);
    assert!(dug.kneel > 0.9);
    let mut tick = 118.0;
    while at(tick).kneel > 0.5 {
        let gone = at(tick).at.distance(dug.at);
        assert!(gone < 0.5, "tick {tick}: {gone} away on its knee");
        tick += STEP;
    }
    assert!(tick < 145.0, "still kneeling at {tick}");
    // It has drawn level with its walk before long.
    let recorded = replay.agent_position(0, 185.0).unwrap();
    let due = crate::agents::placed_position(&replay, &fog, 0, 185.0, recorded, true);
    let behind = at(185.0).at.distance(due);
    assert!(behind < 0.01, "{behind} behind");
}

/// A player's own view draws the boots from what it has seen so far.
#[test]
fn a_seat_plans_no_step_from_a_later_frame() {
    let fog = crate::overlay_fog::FogView {
        on: true,
        focus: Some(0),
        ..default()
    };
    let (_, whole, _) = stretches().into_iter().next().unwrap();
    for cut in [90u64, 124, 160, 200] {
        let (_, mut short, _) = stretches().into_iter().next().unwrap();
        short.frames.retain(|f| f.tick <= cut);
        let at = |replay: &Replay, tick: f32| {
            let mut memo = super::Bodies::default();
            memo.sync(replay, &fog, 0.5);
            let view = super::View {
                fog: &fog,
                ego: crate::ego::EgoInputs {
                    fog: Some(&fog),
                    anchors: None,
                },
                ahead: false,
                durations: [1.0; crate::art::scientist_clips::Clip::ALL.len()],
            };
            super::body_at(replay, &view, &mut memo.clips, 0, tick).unwrap()
        };
        for back in 0..12 {
            let tick = cut as f32 - back as f32 * 0.5;
            assert_eq!(at(&whole, tick), at(&short, tick), "tick {tick} of {cut}");
        }
    }
}

/// The raised toe and the edge of the instep can be below every sole
/// corner when the trailing boot rolls over during work on a hillside.
#[test]
fn kneeling_boot_clears_the_slope_on_its_upper() {
    let ground = |at: Vec2| -0.08 * at.x;
    let turn = Quat::from_xyzw(0.847802, -0.296351, -0.067134, -0.434628).normalize();
    for side in [-1.0, 1.0] {
        let sole = super::lay(turn, side, Vec2::ZERO, 0.0, 0.0, 1.0, &ground);
        for vertex in [
            Vec3::new(0.133, 0.154, -0.089),
            Vec3::new(0.163, 0.172, -0.080),
            Vec3::new(0.186, 0.156, -0.086),
        ] {
            let at = sole.ball + sole.turn * ((vertex - BALL) * Vec3::new(side, 1.0, 1.0));
            assert!(at.y >= ground(at.xz()) - 0.001, "{side}: {at:?}");
        }
    }
}
