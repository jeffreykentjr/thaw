//! Native capture tooling for the look loop (tools/viewer/shotset.py):
//!
//! - [`Settle`]: whether the frame is complete, meaning no world asset or
//!   material texture is still loading and the render pipelines have all
//!   compiled. `--screenshot` waits for it, so a capture never shows a
//!   half-loaded world however slowly a loaded machine starts.
//! - [`CaptureStep`]: a capture's clocks (real and virtual) stand still
//!   until the view settles and then advance a fixed step a frame, so every
//!   animation, tween and pulse is in the same phase on every run, however
//!   many frames loading took. A capture also runs its main schedules
//!   single-threaded, so systems without a declared order between them
//!   run in the same order on every run.
//! - `--clip OUT.rgba --clip-seconds S --clip-fps F`: play from the start
//!   tick at an ordinary speed on a fixed clock of F frames a second and
//!   write every frame as raw RGBA, in order, to OUT (a file or a FIFO that
//!   ffmpeg reads). The motion is the same on every run and on any machine.
//!   With THAW_AUDIO=1 and THAW_AUDIO_RECORD=OUT.wav the sound is recorded in
//!   the clip's own time, frame for frame.
//! - `--live-shot OUT.png`: write OUT once the view settles, again after
//!   every hot reload (dev-assets builds), and whenever OUT is deleted, so
//!   an agent sees an edited GLB, texture or shader, or a component changed
//!   over the remote protocol (dev-brp), without restarting the viewer.

use std::collections::BTreeMap;
use std::io::Write;
use std::sync::mpsc;
use std::time::Duration;

use bevy::asset::VisitAssetDependencies;
use bevy::camera::RenderTarget;
use bevy::ecs::schedule::SingleThreadedExecutor;
use bevy::prelude::*;
use bevy::render::render_resource::PipelineCache;
use bevy::render::view::screenshot::{Screenshot, ScreenshotCaptured};
use bevy::render::{ExtractSchedule, MainWorld, RenderApp};
use bevy::time::TimeUpdateStrategy;
use bevy::world_serialization::WorldAssetRoot;

use crate::art::iso_thermal_material::ThermalTerrainMaterial;
use crate::live::ViewState;
use crate::playback::{Playback, SPEEDS};

#[path = "devtools_bodies.rs"]
pub(crate) mod bodies;
#[path = "devtools_geometry.rs"]
pub(crate) mod geometry_dump;

/// Consecutive complete frames before the view counts as settled.
const SETTLE_FRAMES: u32 = 3;

/// Whether the view is complete; see the module docs.
#[derive(Resource, Default)]
pub struct Settle {
    pipelines_idle: bool,
    complete_frames: u32,
}

impl Settle {
    pub fn settled(&self) -> bool {
        self.complete_frames >= SETTLE_FRAMES
    }
}

/// The fixed clock step of a capture, once settled (see the module docs).
#[derive(Resource, Clone, Copy)]
pub struct CaptureStep(pub Duration);

impl Default for CaptureStep {
    fn default() -> Self {
        CaptureStep(Duration::from_secs_f64(1.0 / 60.0))
    }
}

/// `fixed_clock` puts a one-shot capture (a screenshot or a clip) on the
/// capture clock; a live shot keeps real time.
pub struct SettlePlugin {
    pub fixed_clock: bool,
}
#[derive(SystemSet, Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub(crate) struct CaptureReadinessUpdate;

impl Plugin for SettlePlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<Settle>()
            .add_systems(Last, update_settle.in_set(CaptureReadinessUpdate));
        if self.fixed_clock {
            // The multi-threaded executor runs systems with no declared
            // order between them in a different order from run to run, so
            // a label or a particle can land a frame apart between two
            // captures. A capture runs its main schedules on one thread in
            // their fixed build order instead.
            for_each_main_schedule(app, |s| {
                s.set_executor(SingleThreadedExecutor::new());
            });
            app.init_resource::<CaptureStep>()
                .insert_resource(TimeUpdateStrategy::ManualDuration(Duration::ZERO))
                .add_systems(Last, step_clock.after(update_settle));
        }
        if let Some(render_app) = app.get_sub_app_mut(RenderApp) {
            render_app.add_systems(ExtractSchedule, report_pipelines);
        }
    }
}

fn for_each_main_schedule(app: &mut App, f: impl Fn(&mut Schedule)) {
    app.edit_schedule(First, &f)
        .edit_schedule(PreUpdate, &f)
        .edit_schedule(Update, &f)
        .edit_schedule(PostUpdate, &f)
        .edit_schedule(Last, &f);
}

/// Hold the clocks while incomplete, including a retry at the same clip tick.
fn step_clock(
    settle: Res<Settle>,
    step: Res<CaptureStep>,
    clip: Option<Res<ClipState>>,
    mut strategy: ResMut<TimeUpdateStrategy>,
) {
    *strategy = TimeUpdateStrategy::ManualDuration(
        if settle.settled() && !clip.is_some_and(|c| c.retrying) {
            step.0
        } else {
            Duration::ZERO
        },
    );
}

/// The pipeline cache lives in the render world; copy its state out.
fn report_pipelines(
    mut main_world: ResMut<MainWorld>,
    pipelines: Res<PipelineCache>,
    device: Res<bevy::render::renderer::RenderDevice>,
    sparse_jobs: Option<Res<bevy::render::render_resource::SparseBufferUpdateJobs>>,
) {
    if let Some(mut settle) = main_world.get_resource_mut::<Settle>() {
        settle.pipelines_idle = crate::art::geometry::pipelines_idle(
            &pipelines,
            device.limits().max_storage_buffers_per_shader_stage,
            sparse_jobs.as_ref().map(|jobs| jobs.is_empty()),
        );
    }
}

/// Whether any asset `value` refers to is still loading. Assets the server
/// does not manage (made in code) count as loaded; a failed load counts as
/// finished, so it cannot hold a capture forever.
fn loading(server: &AssetServer, value: &impl VisitAssetDependencies) -> bool {
    let mut pending = false;
    value.visit_dependencies(&mut |id| {
        if let Some((state, _, recursive)) = server.get_load_states(id)
            && (state.is_loading() || recursive.is_loading())
        {
            pending = true;
        }
    });
    pending
}

#[allow(clippy::too_many_arguments)]
fn update_settle(
    mut settle: ResMut<Settle>,
    server: Res<AssetServer>,
    roots: Query<&WorldAssetRoot, Without<crate::art::presentation::StructureVariant>>,
    standard: Res<Assets<StandardMaterial>>,
    drawn_materials: Query<(&MeshMaterial3d<StandardMaterial>, &InheritedVisibility)>,
    thermal: Option<Res<Assets<ThermalTerrainMaterial>>>,
    geometry: Option<Res<crate::art::geometry::GeometryReadiness>>,
    structures: Query<(&crate::art::presentation::StructureVariants, &Visibility)>,
) {
    // Retained structure roots may load ahead of the observed state. Their
    // visible requested scene has the complete dependency/geometry guard below.
    // Only materials on drawn meshes can hold a capture for texture loading.
    let assets_loading = roots.iter().any(|root| {
        server
            .get_load_states(root.id())
            .is_some_and(|(state, _, recursive)| state.is_loading() || recursive.is_loading())
    }) || drawn_materials.iter().any(|(handle, visibility)| {
        visibility.get()
            && standard
                .get(handle.id())
                .is_some_and(|material| loading(&server, material))
    }) || thermal
        .as_ref()
        .is_some_and(|t| t.iter().any(|(_, m)| loading(&server, m)));
    let structure_pending = structures
        .iter()
        .any(|(state, visibility)| *visibility != Visibility::Hidden && !state.settled);
    if assets_loading
        || structure_pending
        || !settle.pipelines_idle
        || geometry.is_some_and(|g| !g.ready())
    {
        settle.complete_frames = 0;
    } else {
        settle.complete_frames = settle.complete_frames.saturating_add(1);
    }
}

/// `--clip`: see the module docs.
#[derive(Resource)]
pub struct Clip {
    pub path: String,
    pub frames: u32,
    pub fps: u32,
    /// Playback speed in ticks a second; `None` plays at the recording's
    /// own tick rate.
    pub speed: Option<f32>,
    /// Frames to hold still first, once the view has settled.
    pub lead_in: u32,
    /// The tick the clip starts on (`--at-tick`); the playhead is put back
    /// there when recording starts, whatever the lead-in did.
    pub start_tick: Option<f32>,
}

#[derive(Resource)]
struct ClipState {
    /// A request canceled after this frame's geometry/fog changed. The
    /// clock stays at that tick until its replacement request is queued.
    retrying: bool,
    settled_frames: u32,
    started: bool,
    requested: u32,
    sender: Option<mpsc::Sender<(u32, Vec<u8>)>>,
    writer: Option<std::thread::JoinHandle<u32>>,
}

pub struct ClipPlugin(pub Clip);

impl Plugin for ClipPlugin {
    fn build(&self, app: &mut App) {
        let clip = &self.0;
        crate::audio::follow_clip(clip.fps);
        let (sender, receiver) = mpsc::channel::<(u32, Vec<u8>)>();
        let path = clip.path.clone();
        let total = clip.frames;
        // Screenshots can finish out of order; the writer puts them back in
        // order before they reach the file.
        let writer = std::thread::spawn(move || {
            let file = std::fs::File::create(&path)
                .unwrap_or_else(|e| panic!("cannot open clip output {path}: {e}"));
            let mut out = std::io::BufWriter::with_capacity(1 << 22, file);
            let mut pending = BTreeMap::new();
            let mut next = 0;
            while next < total {
                let Ok((index, bytes)) = receiver.recv() else {
                    break;
                };
                pending.insert(index, bytes);
                while let Some(bytes) = pending.remove(&next) {
                    out.write_all(&bytes).expect("clip write failed");
                    next += 1;
                }
            }
            out.flush().expect("clip write failed");
            next
        });
        app.insert_resource(CaptureStep(Duration::from_secs_f64(
            1.0 / f64::from(clip.fps.max(1)),
        )))
        .insert_resource(Clip {
            path: clip.path.clone(),
            frames: clip.frames,
            fps: clip.fps,
            speed: clip.speed,
            lead_in: clip.lead_in,
            start_tick: clip.start_tick,
        })
        .insert_resource(ClipState {
            retrying: false,
            settled_frames: 0,
            started: false,
            requested: 0,
            sender: Some(sender),
            writer: Some(writer),
        })
        .add_systems(
            PreUpdate,
            record_clip
                .in_set(crate::playback::StateWrite::Playback)
                .after(crate::playback::advance)
                .run_if(in_state(ViewState::Ready)),
        )
        .add_systems(Update, tag_motion_bones)
        .add_systems(
            Last,
            bodies::log_bodies
                .after(log_motion_frame)
                .before(finish_clip),
        )
        .add_systems(
            Last,
            (
                cancel_incomplete_clip_request,
                log_clip_frame,
                log_motion_frame,
                sound_clip_frame,
                finish_clip,
            )
                .chain()
                .after(CaptureReadinessUpdate)
                .before(step_clock),
        );
    }
}

/// The offscreen image the cameras draw into (`capture::render_offscreen`).
fn offscreen_target(targets: &Query<&RenderTarget>) -> Option<RenderTarget> {
    let image = |target: &&RenderTarget| matches!(target, RenderTarget::Image(_));
    targets.iter().find(image).cloned()
}

fn record_clip(
    mut commands: Commands,
    clip: Res<Clip>,
    mut state: ResMut<ClipState>,
    settle: Res<Settle>,
    replay: Res<crate::replay::ReplayRes>,
    mut pb: ResMut<Playback>,
    targets: Query<&RenderTarget>,
) {
    if !settle.settled() {
        return;
    }
    if !state.started {
        pb.playing = false;
        state.settled_frames += 1;
        if state.settled_frames < clip.lead_in {
            return;
        }
        let speed = clip
            .speed
            .unwrap_or(replay.episode.tick_rate.unwrap_or(60.0));
        pb.speed_idx = SPEEDS
            .iter()
            .enumerate()
            .min_by(|a, b| (a.1 - speed).abs().total_cmp(&(b.1 - speed).abs()))
            .map_or(0, |(i, _)| i);
        pb.following = false;
        pb.playing = true;
        if let Some(tick) = clip.start_tick {
            pb.tick = tick;
        }
        state.started = true;
        println!(
            "clip: {} frames at {} fps from tick {:.0} at {} ticks/s",
            clip.frames,
            clip.fps,
            pb.tick,
            pb.speed()
        );
    }
    if state.requested >= clip.frames {
        return;
    }
    let Some(target) = offscreen_target(&targets) else {
        return;
    };
    let Some(sender) = state.sender.clone() else {
        return;
    };
    let index = state.requested;
    state.requested += 1;
    state.retrying = false;
    commands
        .spawn((Screenshot(target), PendingClipCapture(index)))
        .observe(move |shot: On<ScreenshotCaptured>| {
            let image = &shot.image;
            let bytes = image.data.clone().unwrap_or_default();
            let _ = sender.send((index, bytes));
        });
}

#[derive(Component)]
struct PendingClipCapture(u32);

/// A request uses the tick set before the scene schedules. A changed public
/// key or newly visible detail may invalidate it later in that same frame.
/// Cancel before extraction and logging, then retry that index at that tick.
fn cancel_incomplete_clip_request(
    mut commands: Commands,
    settle: Res<Settle>,
    mut state: ResMut<ClipState>,
    pending: Query<(Entity, &PendingClipCapture)>,
) {
    for (entity, shot) in &pending {
        if settle.settled() {
            commands.entity(entity).remove::<PendingClipCapture>();
        } else {
            assert_eq!(
                shot.0 + 1,
                state.requested,
                "only this frame's latest request may be canceled"
            );
            commands.entity(entity).despawn();
            state.requested -= 1;
            state.retrying = true;
        }
    }
}

/// One line per recorded frame in the clip log: the frame, the tick, the
/// art camera's position as drawn (`camera`) and before the effect shake
/// (`rig`, what the follow camera itself did), and each scientist's screen
/// position, so motion can be checked against the camera without reading
/// pixels.
#[allow(clippy::too_many_arguments)]
fn log_clip_frame(
    state: Res<ClipState>,
    pb: Option<Res<Playback>>,
    actors: Option<Res<ActorScreen>>,
    camera: Query<&Transform, With<crate::camera::IsoCamera>>,
    shake: Option<Res<crate::fx::shake::ShakeState>>,
    fx: Option<Res<crate::fx::FxSettings>>,
    clock: Option<Res<crate::fx::FxClock>>,
    rig: Option<Res<crate::camera::CameraRig>>,
    mut logged: Local<u32>,
) {
    let Some(pb) = pb else {
        return;
    };
    if *logged >= state.requested {
        return;
    }
    *logged = state.requested;
    let Ok(t) = camera.single() else {
        return;
    };
    let cam = t.translation;
    // The same offset fx::shake::apply added this frame, taken back out.
    let mut shake_offset = Vec3::ZERO;
    if let (Some(shake), Some(fx), Some(clock), Some(rig)) = (shake, fx, clock, rig)
        && let Some(jolt) = shake.jolt.filter(|_| !clock.fast)
        && fx.shake > 0.0
    {
        let px = crate::fx::shake::offset(jolt.strength * fx.shake, jolt.tick, shake.since);
        shake_offset = (t.right().as_vec3() * px.x + t.up().as_vec3() * px.y) * rig.scale;
    }
    let base = cam - shake_offset;
    let actors = actors.map_or(String::new(), |a| {
        a.0.iter()
            .map(|(k, p)| format!(" s{k} {:.1} {:.1}", p.x, p.y))
            .collect()
    });
    println!(
        "clip frame {} tick {:.3} camera {:.4} {:.4} {:.4} rig {:.4} {:.4} {:.4}{actors}",
        *logged - 1,
        pb.tick,
        cam.x,
        cam.y,
        cam.z,
        base.x,
        base.y,
        base.z
    );
}

/// The feet and wrists the motion log follows, in its order.
const MOTION_BONES: [&str; 4] = ["Foot.L", "Foot.R", "Wrist.L", "Wrist.R"];

/// A foot or wrist bone of scientist `agent` (`slot` indexes
/// [`MOTION_BONES`]), tagged for the clip's motion log.
#[derive(Component)]
struct MotionBone {
    agent: usize,
    slot: usize,
}

/// Tag the feet and wrists of each suit once its scene has spawned.
#[allow(clippy::type_complexity)]
fn tag_motion_bones(
    mut commands: Commands,
    named: Query<(Entity, &Name), (Added<Name>, Without<MotionBone>)>,
    parents: Query<&ChildOf>,
    agents: Query<&crate::art::iso_world::IsoAgent>,
) {
    for (entity, name) in &named {
        // glTF node names can carry an exporter prefix; match the tail.
        let tail = name.as_str().rsplit([':', '|']).next().unwrap_or("");
        let Some(slot) = MOTION_BONES.iter().position(|b| *b == tail) else {
            continue;
        };
        if let Some(agent) = parents
            .iter_ancestors(entity)
            .find_map(|ancestor| agents.get(ancestor).ok())
        {
            commands.entity(entity).insert(MotionBone {
                agent: agent.index(),
                slot,
            });
        }
    }
}

fn v3(v: Vec3) -> [f32; 3] {
    [v.x, v.y, v.z]
}

/// A scientist's entry in the motion log before its bones and reach: its
/// root position, facing in degrees and opacity when drawn, and its scale in
/// world units to one authored meter of the suit, which sits in a shell under
/// the root.
fn scientist_entry(root: &GlobalTransform, drawn: bool, solid: f32) -> serde_json::Value {
    let (scale, turn, at) = root.to_scale_rotation_translation();
    let facing = turn * Vec3::Z;
    serde_json::json!({
        "p": drawn.then_some(v3(at)),
        "yaw": drawn.then_some(facing.x.atan2(facing.z).to_degrees()),
        "alpha": if drawn { solid } else { 0.0 },
        "scale": scale.x * crate::art::iso_world::SCIENTIST_SHELL_SCALE,
        "drawn": drawn,
        "bones": [null, null, null, null],
    })
}

/// One `motion {json}` line per recorded frame, beside the `clip frame`
/// line, for tools/viewer/motion_metrics.py: the camera's mode, world
/// position, rotation, vertical field of view and aspect ratio; each
/// scientist's scale (world units to one authored suit meter), opacity and
/// whether it is drawn, and for a drawn one its root, facing, feet and wrists in world
/// space and the work its beat lands on with the tick the action resolved;
/// and each drawn creature's position, kind and footprint radius in world
/// units. Everything is read from transforms after propagation, so it is
/// what the frame drew. Static imported scene roots with visible mesh
/// descendants carry their asset paths and propagated transforms for local
/// camera-surface checks against those meshes.
#[derive(bevy::ecs::system::SystemParam)]
struct MotionAssetRoots<'w, 's> {
    server: Res<'w, AssetServer>,
    roots: Query<'w, 's, (Entity, &'static WorldAssetRoot, &'static GlobalTransform)>,
    children: Query<'w, 's, &'static Children>,
    mesh_visibility: Query<'w, 's, &'static InheritedVisibility, With<Mesh3d>>,
}

#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn log_motion_frame(
    state: Res<ClipState>,
    pb: Option<Res<Playback>>,
    rig: Option<Res<crate::camera::CameraRig>>,
    camera: Query<(&GlobalTransform, &Projection), With<crate::camera::IsoCamera>>,
    agents: Query<(
        &crate::art::iso_world::IsoAgent,
        &GlobalTransform,
        &InheritedVisibility,
        &crate::art::presence::Solid,
    )>,
    bones: Query<(&MotionBone, &GlobalTransform)>,
    targets: Option<Res<crate::fx::bones::BeatTargets>>,
    fauna: Query<(
        Entity,
        &crate::art::iso_world::IsoFauna,
        &GlobalTransform,
        &InheritedVisibility,
    )>,
    models: Query<(
        &crate::art::iso_world::IsoFaunaModel,
        &ChildOf,
        &InheritedVisibility,
    )>,
    footprints: Option<Res<crate::art::fauna_footprint::Footprints>>,
    contact: Option<Res<crate::ego::ViewModelContact>>,
    view_models: Query<(&GlobalTransform, &InheritedVisibility), With<crate::ego::ViewModel>>,
    world: MotionAssetRoots,
    geometry: geometry_dump::InstalledGeometry,
    mut logged: Local<u32>,
) {
    let Some(pb) = pb else {
        return;
    };
    if *logged >= state.requested {
        return;
    }
    *logged = state.requested;
    let Ok((cam, projection)) = camera.single() else {
        return;
    };
    let (_, rotation, translation) = cam.to_scale_rotation_translation();
    let (fov, aspect) = match projection {
        Projection::Perspective(p) => (Some(p.fov.to_degrees()), Some(p.aspect_ratio)),
        _ => (None, None),
    };
    let mut scientists = BTreeMap::new();
    // A scientist this frame does not draw logs no position: in a seat
    // capture its transform may still hold a place the seat cannot see.
    for (agent, t, vis, solid) in &agents {
        scientists
            .entry(agent.index())
            .or_insert_with(|| scientist_entry(t, vis.get(), solid.0));
    }
    for (bone, t) in &bones {
        if let Some(entry) = scientists.get_mut(&bone.agent)
            && entry["drawn"] == true
        {
            entry["bones"][bone.slot] = serde_json::json!(v3(t.translation()));
        }
    }
    if let Some(targets) = targets {
        for (k, target) in targets.0.iter().enumerate() {
            if let (Some((kind, tick, at)), Some(entry)) = (target, scientists.get_mut(&k))
                && entry["drawn"] == true
            {
                entry["reach"] = serde_json::json!({
                    "kind": format!("{kind:?}").to_lowercase(),
                    "tick": tick,
                    "at": v3(*at),
                });
            }
        }
    }
    let mut creatures = BTreeMap::new();
    let mut roots = BTreeMap::new();
    for (entity, slot, t, vis) in &fauna {
        if vis.get() {
            let (scale, _, at) = t.to_scale_rotation_translation();
            roots.insert(entity, (slot.index(), at, scale.x));
        }
    }
    for (model, parent, vis) in &models {
        let Some(&(slot, at, scale)) = roots.get(&parent.parent()) else {
            continue;
        };
        if !vis.get() {
            continue;
        }
        let radius = footprints.as_ref().map(|f| f.radius(model.kind()) * scale);
        creatures.entry(slot).or_insert_with(
            || serde_json::json!({"p": v3(at), "kind": model.kind(), "radius": radius}),
        );
    }
    let world_assets: Vec<_> = world
        .roots
        .iter()
        .filter(|(entity, _, _)| {
            visible_mesh_below(*entity, &world.children, &world.mesh_visibility)
        })
        .filter_map(|(entity, root, transform)| {
            let path = world.server.get_path(root.0.id())?;
            Some(serde_json::json!({
                "root": entity.to_bits().to_string(),
                "path": path.to_string(),
                "transform": transform.to_matrix().to_cols_array(),
            }))
        })
        .collect();
    let line = serde_json::json!({
        "frame": *logged - 1,
        "tick": pb.tick,
        "mode": rig.map(|r| format!("{:?}", r.mode)),
        "camera": {"p": v3(translation), "q": [rotation.x, rotation.y, rotation.z, rotation.w], "fov": fov, "aspect": aspect},
        "scientists": scientists,
        "fauna": creatures,
        "world_assets": world_assets,
        "view_model": contact.and_then(|c| c.0).and_then(|(kind, impact, _, site)| {
            let (root, visible) = view_models.single().ok()?;
            view_model_entry(kind, impact, site, root, visible.get())
        }),
    });
    println!("motion {line}");
    if *logged == 1
        && let Some(path) = std::env::var_os("THAW_CAPTURE_GEOMETRY")
    {
        match geometry.write(std::path::Path::new(&path), pb.tick) {
            Ok(()) => println!("capture geometry: {}", path.to_string_lossy()),
            Err(error) => error!("Capture geometry dump failed: {error}"),
        }
    }
}

/// A loaded root alone cannot establish that a mesh was visible. Read the
/// same propagated visibility used for the frame's actor samples.
fn visible_mesh_below(
    root: Entity,
    children: &Query<&Children>,
    meshes: &Query<&InheritedVisibility, With<Mesh3d>>,
) -> bool {
    std::iter::once(root)
        .chain(children.iter_descendants(root))
        .any(|entity| meshes.get(entity).is_ok_and(|visibility| visibility.get()))
}

/// Read the propagated attachment, including any late camera effects. The
/// pose system's requested point can precede those effects and is not the
/// point rendered in this frame.
fn view_model_entry(
    kind: crate::fx::beats::BeatKind,
    impact: f32,
    site: Vec3,
    root: &GlobalTransform,
    drawn: bool,
) -> Option<serde_json::Value> {
    drawn.then(|| {
        serde_json::json!({
            "kind": format!("{kind:?}").to_lowercase(),
            "impact": impact,
            "contact": v3(root.transform_point(crate::ego::contact_point(kind))),
            "target": v3(site),
        })
    })
}

/// Give the frame its sound (`THAW_AUDIO_RECORD`) once it is sure to stay.
fn sound_clip_frame(state: Res<ClipState>, mut sounded: Local<u32>) {
    if *sounded < state.requested {
        *sounded = state.requested;
        crate::audio::clip_frame(*sounded);
    }
}

fn finish_clip(mut state: ResMut<ClipState>, clip: Res<Clip>, mut exit: MessageWriter<AppExit>) {
    if state.requested < clip.frames || state.writer.is_none() {
        return;
    }
    // Drop the resource's sender; the observers hold the others, and the
    // writer ends once every frame is in.
    state.sender = None;
    if state.writer.as_ref().is_some_and(|w| w.is_finished()) {
        let written = state.writer.take().map_or(0, |w| w.join().unwrap_or(0));
        println!("clip: wrote {written} frames to {}", clip.path);
        exit.write(if written == clip.frames {
            AppExit::Success
        } else {
            eprintln!("clip: expected {} frames, received {written}", clip.frames);
            AppExit::error()
        });
    }
}

#[cfg(test)]
mod clip_tests {
    use super::*;

    #[test]
    fn canceled_clip_requests_emit_no_logs_and_retry_at_the_reached_tick() {
        let output = std::process::Command::new(std::env::current_exe().unwrap())
            .args([
                "--exact",
                "devtools::clip_tests::clip_retry_log_probe",
                "--nocapture",
            ])
            .env("THAW_TEST_CLIP_RETRY", "1")
            .output()
            .unwrap();
        assert!(
            output.status.success(),
            "{}",
            String::from_utf8_lossy(&output.stderr)
        );
        let stdout = String::from_utf8(output.stdout).unwrap();
        let motions: Vec<serde_json::Value> = stdout
            .lines()
            .filter_map(|line| line.strip_prefix("motion "))
            .map(|line| serde_json::from_str(line).unwrap())
            .collect();
        assert_eq!(motions.len(), 3, "{stdout}");
        for (index, line) in motions.iter().enumerate() {
            assert_eq!(line["frame"], index);
            assert_eq!(line["tick"].as_f64(), Some((42 + index) as f64));
        }
        let clips: Vec<_> = stdout
            .lines()
            .filter(|line| line.starts_with("clip frame "))
            .collect();
        assert_eq!(clips.len(), 3, "{stdout}");
        for (index, line) in clips.iter().enumerate() {
            assert!(
                line.starts_with(&format!("clip frame {index} tick {}.000 ", 42 + index)),
                "{stdout}"
            );
        }
    }

    #[test]
    fn clip_retry_log_probe() {
        if std::env::var_os("THAW_TEST_CLIP_RETRY").is_none() {
            return;
        }
        let mut app = App::new();
        // The production motion logger also resolves static scene asset paths.
        app.add_plugins((MinimalPlugins, AssetPlugin::default()));
        let (sender, _receiver) = mpsc::channel();
        app.insert_resource(Settle {
            pipelines_idle: true,
            complete_frames: 3,
        })
        .insert_resource(CaptureStep(Duration::from_secs_f64(1.0 / 60.0)))
        .insert_resource(TimeUpdateStrategy::ManualDuration(Duration::ZERO))
        .insert_resource(Playback {
            tick: 42.0,
            playing: true,
            speed_idx: 2,
            following: false,
        })
        .insert_resource(crate::replay::ReplayRes(crate::replay::Replay {
            frames: vec![
                crate::replay::Frame {
                    tick: 0,
                    ..default()
                },
                crate::replay::Frame {
                    tick: 100,
                    ..default()
                },
            ],
            ..default()
        }))
        .insert_resource(Clip {
            path: "unused-retry-output".into(),
            frames: 3,
            fps: 60,
            speed: None,
            lead_in: 0,
            start_tick: None,
        })
        .insert_resource(ClipState {
            retrying: false,
            settled_frames: 0,
            started: true,
            requested: 0,
            sender: Some(sender),
            writer: None,
        })
        .add_systems(PreUpdate, (crate::playback::advance, record_clip).chain())
        .add_systems(
            Last,
            (
                cancel_incomplete_clip_request,
                log_clip_frame,
                log_motion_frame,
                step_clock,
            )
                .chain(),
        );
        app.world_mut().spawn((
            crate::camera::IsoCamera,
            Transform::default(),
            GlobalTransform::default(),
            Projection::Perspective(default()),
            RenderTarget::Image(Handle::<Image>::default().into()),
        ));
        app.update();
        assert_eq!(app.world().resource::<ClipState>().requested, 1);
        // This frame queues tick 43 in PreUpdate and becomes incomplete in
        // Update, as a public key/required geometry change does in the app.
        #[derive(Resource)]
        struct Invalidate(bool);
        app.insert_resource(Invalidate(true)).add_systems(
            Update,
            |mut flag: ResMut<Invalidate>, mut settle: ResMut<Settle>| {
                if flag.0 {
                    settle.complete_frames = 0;
                    flag.0 = false;
                }
            },
        );
        app.update();
        assert_eq!(app.world().resource::<Playback>().tick, 43.0);
        assert_eq!(app.world().resource::<ClipState>().requested, 1);
        assert!(app.world().resource::<ClipState>().retrying);
        assert_eq!(
            app.world_mut()
                .query::<&PendingClipCapture>()
                .iter(app.world())
                .count(),
            0
        );
        for _ in 0..2 {
            app.update();
            assert_eq!(app.world().resource::<Playback>().tick, 43.0);
            assert_eq!(app.world().resource::<ClipState>().requested, 1);
        }
        app.world_mut().resource_mut::<Settle>().complete_frames = 3;
        app.update();
        assert_eq!(app.world().resource::<Playback>().tick, 43.0);
        assert_eq!(app.world().resource::<ClipState>().requested, 2);
        assert!(!app.world().resource::<ClipState>().retrying);
        app.update();
        assert_eq!(app.world().resource::<Playback>().tick, 44.0);
        assert_eq!(app.world().resource::<ClipState>().requested, 3);
    }

    #[test]
    fn view_model_contact_uses_the_propagated_camera_attachment() {
        use crate::fx::beats::BeatKind;
        let camera = GlobalTransform::from(
            Transform::from_xyz(4.0, 2.0, -3.0).with_rotation(Quat::from_rotation_y(0.7)),
        );
        let pose = Transform::from_xyz(0.2, -0.1, -0.5);
        let root = camera.mul_transform(pose);
        let site = Vec3::new(5.0, 1.0, -4.0);
        let entry = view_model_entry(BeatKind::Gather, 42.0, site, &root, true).unwrap();
        let expected = camera
            .transform_point(pose.transform_point(crate::ego::contact_point(BeatKind::Gather)));
        for (i, coordinate) in expected.to_array().into_iter().enumerate() {
            assert!((entry["contact"][i].as_f64().unwrap() - f64::from(coordinate)).abs() < 1e-6);
        }
        assert_eq!(entry["target"], serde_json::json!(v3(site)));
        assert!(view_model_entry(BeatKind::Gather, 42.0, site, &root, false).is_none());
    }

    #[test]
    fn incomplete_or_failed_clip_writer_exits_with_error() {
        for panic in [false, true] {
            let writer = std::thread::spawn(move || {
                assert!(!panic, "simulated broken output stream");
                9
            });
            let deadline = std::time::Instant::now() + Duration::from_secs(2);
            while !writer.is_finished() {
                assert!(std::time::Instant::now() < deadline);
                std::thread::sleep(Duration::from_millis(1));
            }
            let mut app = App::new();
            app.add_message::<AppExit>()
                .insert_resource(Clip {
                    path: "unused-test-output".into(),
                    frames: 10,
                    fps: 30,
                    speed: None,
                    lead_in: 0,
                    start_tick: None,
                })
                .insert_resource(ClipState {
                    retrying: false,
                    settled_frames: 0,
                    started: true,
                    requested: 10,
                    sender: None,
                    writer: Some(writer),
                })
                .add_systems(Update, finish_clip);
            app.update();
            let exits = app.world().resource::<Messages<AppExit>>();
            assert!(exits.get_cursor().read(exits).any(AppExit::is_error));
        }
    }

    #[test]
    fn the_motion_log_scale_is_one_authored_suit_meter() {
        use crate::art::iso_world::{SCIENTIST_ROOT_SCALE, SCIENTIST_SHELL_SCALE};
        // A suit grown with zoom: the root's scale times the shell's.
        let root = GlobalTransform::from(
            Transform::from_xyz(3.0, 0.0, 4.0).with_scale(Vec3::splat(SCIENTIST_ROOT_SCALE * 1.5)),
        );
        let entry = scientist_entry(&root, true, 1.0);
        let scale = entry["scale"].as_f64().unwrap() as f32;
        let expected = SCIENTIST_ROOT_SCALE * 1.5 * SCIENTIST_SHELL_SCALE;
        assert!((scale - expected).abs() < 1e-4, "{scale} != {expected}");
        // A suit the frame does not draw logs no position.
        assert!(scientist_entry(&root, false, 1.0)["p"].is_null());
    }

    #[test]
    fn the_motion_log_tells_a_suits_facing_and_opacity() {
        let root = GlobalTransform::from(Transform::from_rotation(Quat::from_rotation_y(
            90f32.to_radians(),
        )));
        let entry = scientist_entry(&root, true, 0.25);
        assert!((entry["yaw"].as_f64().unwrap() - 90.0).abs() < 1e-3);
        assert_eq!(entry["alpha"], 0.25);
        let hidden = scientist_entry(&root, false, 1.0);
        assert!(hidden["yaw"].is_null());
        assert_eq!(hidden["alpha"], 0.0);
    }

    #[test]
    fn motion_asset_roots_require_a_visible_mesh_descendant() {
        use bevy::ecs::system::SystemState;
        let mut world = World::new();
        let root = world.spawn_empty().id();
        let holder = world.spawn(ChildOf(root)).id();
        let mesh = world
            .spawn((
                ChildOf(holder),
                Mesh3d::default(),
                InheritedVisibility::HIDDEN,
            ))
            .id();
        let mut queries = SystemState::<(
            Query<&Children>,
            Query<&InheritedVisibility, With<Mesh3d>>,
        )>::new(&mut world);
        {
            let (children, meshes) = queries.get(&world).unwrap();
            assert!(!visible_mesh_below(root, &children, &meshes));
        }
        world.entity_mut(mesh).insert(InheritedVisibility::VISIBLE);
        {
            let (children, meshes) = queries.get(&world).unwrap();
            assert!(visible_mesh_below(root, &children, &meshes));
        }
        world.entity_mut(mesh).remove::<Mesh3d>();
        let (children, meshes) = queries.get(&world).unwrap();
        assert!(!visible_mesh_below(root, &children, &meshes));
    }

    #[test]
    fn feet_and_wrists_of_a_suit_are_tagged_for_the_motion_log() {
        use crate::art::iso_world::IsoAgent;
        let mut app = App::new();
        app.add_systems(Update, tag_motion_bones);
        let world = app.world_mut();
        let suit = world.spawn(IsoAgent::for_test(2)).id();
        let armature = world.spawn((Name::new("Armature"), ChildOf(suit))).id();
        let foot = world.spawn((Name::new("Foot.R"), ChildOf(armature))).id();
        let wrist = world
            .spawn((Name::new("rig:Wrist.L"), ChildOf(armature)))
            .id();
        let other = world
            .spawn((Name::new("UpperArm.L"), ChildOf(armature)))
            .id();
        let loose = world.spawn(Name::new("Foot.L")).id();
        app.update();
        let world = app.world();
        let tag = |e: Entity| world.get::<MotionBone>(e).map(|b| (b.agent, b.slot));
        assert_eq!(tag(foot), Some((2, 1)));
        assert_eq!(tag(wrist), Some((2, 2)));
        assert_eq!(tag(other), None);
        assert_eq!(tag(loose), None);
    }
}

/// `--live-shot`: see the module docs.
#[derive(Resource)]
pub struct LiveShot {
    pub path: String,
    /// A reload was seen since the last shot (the first shot is pending
    /// from the start).
    dirty: bool,
    /// Frames the view has stayed settled since the last reload.
    quiet: u32,
    /// A shot is on its way to disk.
    writing: std::sync::Arc<std::sync::atomic::AtomicBool>,
}

impl LiveShot {
    pub fn new(path: String) -> Self {
        LiveShot {
            path,
            dirty: true,
            quiet: 0,
            writing: default(),
        }
    }
}

pub struct LiveShotPlugin;

impl Plugin for LiveShotPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(
            Last,
            live_shot
                .after(update_settle)
                .run_if(in_state(ViewState::Ready)),
        );
    }
}

#[allow(clippy::too_many_arguments)]
fn live_shot(
    mut commands: Commands,
    mut live: ResMut<LiveShot>,
    settle: Res<Settle>,
    mut images: MessageReader<AssetEvent<Image>>,
    mut worlds: MessageReader<AssetEvent<bevy::world_serialization::WorldAsset>>,
    mut shaders: MessageReader<AssetEvent<bevy::shader::Shader>>,
    mut meshes: MessageReader<AssetEvent<Mesh>>,
    targets: Query<&RenderTarget>,
) {
    let modified = images
        .read()
        .any(|e| matches!(e, AssetEvent::Modified { .. }))
        | worlds
            .read()
            .any(|e| matches!(e, AssetEvent::Modified { .. }))
        | shaders
            .read()
            .any(|e| matches!(e, AssetEvent::Modified { .. }))
        | meshes
            .read()
            .any(|e| matches!(e, AssetEvent::Modified { .. }));
    let writing = live.writing.load(std::sync::atomic::Ordering::Acquire);
    // Deleting the file asks for a fresh shot.
    let requested = !live.dirty && !writing && !std::path::Path::new(&live.path).exists();
    if modified || requested {
        live.dirty = true;
        live.quiet = 0;
    }
    if !live.dirty || !settle.settled() {
        return;
    }
    // A few more frames let respawned scenes and their materials land.
    live.quiet += 1;
    if live.quiet < 10 {
        return;
    }
    let Some(target) = offscreen_target(&targets) else {
        return;
    };
    live.dirty = false;
    live.quiet = 0;
    live.writing
        .store(true, std::sync::atomic::Ordering::Release);
    let writing = live.writing.clone();
    let path = live.path.clone();
    commands
        .spawn(Screenshot(target))
        .observe(move |shot: On<ScreenshotCaptured>| {
            // Write beside the target and rename, so a reader never sees a
            // half-written file.
            let tmp = format!("{path}.tmp.png");
            let saved = shot
                .image
                .clone()
                .try_into_dynamic()
                .map_err(|e| e.to_string())
                .and_then(|image| image.to_rgb8().save(&tmp).map_err(|e| e.to_string()))
                .and_then(|()| std::fs::rename(&tmp, &path).map_err(|e| e.to_string()));
            match saved {
                Ok(()) => println!("live-shot: {path}"),
                Err(e) => eprintln!("live-shot: cannot write {path}: {e}"),
            }
            writing.store(false, std::sync::atomic::Ordering::Release);
        });
}

/// `--world-only`: hide the HUD so the frame holds the world alone, for
/// measuring against targets that have no HUD. That is every root UI node
/// (the look's screen-space sun-corner glare and edge clouds included, as
/// the pass-band baselines were measured without them) and everything the
/// overlay camera draws in world space: zone markers and plates, role and
/// edge markers, labels and speech bubbles (`Text2d`, `Mesh2d`, `Sprite`).
/// World effects (particles, ground rings, telegraphs) are 3D and stay,
/// apart from the readout emitters that `fx::WorldOnlyFrame` turns off.
/// Runs after every HUD system has set its visibility for the frame.
pub struct WorldOnlyPlugin;

impl Plugin for WorldOnlyPlugin {
    fn build(&self, app: &mut App) {
        app.insert_resource(crate::fx::WorldOnlyFrame(true));
        app.add_systems(
            PostUpdate,
            hide_hud
                .after(crate::intent::IntentSystems)
                .before(bevy::camera::visibility::VisibilitySystems::VisibilityPropagate),
        );
    }
}

/// The look's screen-space atmosphere (sun glare, edge haze) is part of
/// the world frame and stays.
#[allow(clippy::type_complexity)]
fn hide_hud(
    mut roots: Query<
        &mut Visibility,
        (
            With<Node>,
            Without<ChildOf>,
            Without<crate::look::WorldOverlay>,
        ),
    >,
    mut overlay: Query<
        &mut Visibility,
        (
            Or<(With<Text2d>, With<Mesh2d>, With<Sprite>)>,
            Without<Node>,
            Without<crate::intent::ArcRibbon>,
            Without<crate::pings::PingRings>,
        ),
    >,
    // The first-person message ribbons and the ping rings: 3D meshes, but
    // overlays.
    mut ribbons: Query<
        &mut Visibility,
        (
            Or<(
                With<crate::intent::ArcRibbon>,
                With<crate::pings::PingRings>,
            )>,
            Without<Node>,
        ),
    >,
) {
    for mut visibility in roots
        .iter_mut()
        .chain(overlay.iter_mut())
        .chain(ribbons.iter_mut())
    {
        if *visibility != Visibility::Hidden {
            *visibility = Visibility::Hidden;
        }
    }
}

/// Where each scientist stands on screen (its ground contact projected by
/// the art camera, in 1920x1080-style viewport pixels), for the framing
/// guard in shotset.py.
#[derive(Resource, Default)]
pub struct ActorScreen(pub Vec<(usize, Vec2)>);

impl ActorScreen {
    /// One line per scientist, as `capture actor: K X Y`.
    pub fn lines(&self) -> String {
        self.0
            .iter()
            .map(|(k, p)| format!("capture actor: {k} {:.1} {:.1}", p.x, p.y))
            .collect::<Vec<_>>()
            .join("\n")
    }
}

pub struct ActorScreenPlugin;

impl Plugin for ActorScreenPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<ActorScreen>().add_systems(
            PostUpdate,
            project_actors.after(bevy::transform::TransformSystems::Propagate),
        );
    }
}

fn project_actors(
    mut screen: ResMut<ActorScreen>,
    camera: Query<(&Camera, &GlobalTransform), With<crate::camera::IsoCamera>>,
    agents: Query<(&crate::art::iso_world::IsoAgent, &GlobalTransform)>,
) {
    screen.0.clear();
    let Ok((camera, at)) = camera.single() else {
        return;
    };
    let mut found: Vec<_> = agents
        .iter()
        .filter_map(|(agent, t)| {
            camera
                .world_to_viewport(at, t.translation())
                .ok()
                .map(|p| (agent.index(), p))
        })
        .collect();
    found.sort_by_key(|(k, _)| *k);
    found.dedup_by_key(|(k, _)| *k);
    screen.0 = found;
}

/// Screen rectangles of HUD panels that shotset crops for close review, as
/// `(name, x, y, width, height)` in physical pixels. Shotset checks the
/// Move key and crops the call log with its surrounding panel stack.
#[derive(Resource, Default)]
pub struct UiRects(pub Vec<(&'static str, Vec4)>);

impl UiRects {
    /// One line per panel, as `capture ui: NAME X Y W H`.
    pub fn lines(&self) -> String {
        self.0
            .iter()
            .map(|(name, r)| {
                format!(
                    "capture ui: {name} {:.0} {:.0} {:.0} {:.0}",
                    r.x, r.y, r.z, r.w
                )
            })
            .collect::<Vec<_>>()
            .join("\n")
    }
}

pub struct UiRectsPlugin;

impl Plugin for UiRectsPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<UiRects>().add_systems(
            PostUpdate,
            record_ui_rects.after(bevy::ui::UiSystems::Layout),
        );
    }
}

fn record_ui_rects(
    mut rects: ResMut<UiRects>,
    logs: Query<Entity, With<crate::seat::controls::LogBox>>,
    chips: Query<(Entity, &crate::seat::controls::Chip)>,
    nodes: Query<(
        &ComputedNode,
        &bevy::ui::UiGlobalTransform,
        &InheritedVisibility,
    )>,
    parents: Query<&ChildOf>,
) {
    rects.0.clear();
    let rect = |entity: Entity| {
        let (node, at, visible) = nodes.get(entity).ok()?;
        (visible.get() && node.size.x >= 1.0).then(|| {
            let (center, size) = (at.translation, node.size);
            Vec4::new(
                center.x - size.x / 2.0,
                center.y - size.y / 2.0,
                size.x,
                size.y,
            )
        })
    };
    for (entity, chip) in &chips {
        if *chip == crate::seat::controls::Chip::Kind(crate::seat::input::ActionKind::Move)
            && let Some(r) = rect(entity)
        {
            rects.0.push(("move_key", r));
        }
    }
    for log in &logs {
        let Some(r) = rect(log) else {
            continue;
        };
        rects.0.push(("log", r));
        // Ancestors up to the tallest one that is not full-screen: the
        // whole panel stack the log sits in.
        let mut stack = r;
        let mut at = log;
        while let Ok(parent) = parents.get(at) {
            at = parent.parent();
            match rect(at) {
                Some(p) if p.z < 1200.0 && p.w < 1000.0 => stack = p,
                _ => break,
            }
        }
        rects.0.push(("log_stack", stack));
    }
}

/// `--sun-azimuth DEG` / `--fill-azimuth DEG`: override the look's key and
/// fill azimuths (`look::DirLight::azimuth_deg`) and keep everything else
/// the build has. shotset renders the seat_3244 world frame a second time
/// with the rig mirrored, because that target was painted with the key on
/// the screen right while the rig lights from the left.
#[derive(Resource, Clone, Copy)]
pub struct RigOverride {
    pub sun: Option<f32>,
    pub fill: Option<f32>,
}

pub struct RigOverridePlugin(pub RigOverride);

impl Plugin for RigOverridePlugin {
    fn build(&self, app: &mut App) {
        app.insert_resource(self.0)
            .add_systems(PreStartup, override_rig)
            .add_systems(PreUpdate, override_rig);
    }
}

fn override_rig(rig: Res<RigOverride>, mut look: ResMut<crate::look::LookConfig>) {
    if let Some(sun) = rig.sun
        && look.look.sun.azimuth_deg != sun
    {
        look.look.sun.azimuth_deg = sun;
    }
    if let Some(fill) = rig.fill
        && look.look.fill.azimuth_deg != fill
    {
        look.look.fill.azimuth_deg = fill;
    }
}

#[cfg(test)]
mod settle_tests {
    use super::*;
    use bevy::asset::{AssetLoader, LoadContext, io::Reader};
    use bevy::ecs::system::RunSystemOnce;
    use bevy::world_serialization::WorldAsset;
    use std::sync::{Arc, Mutex};
    use std::task::{Poll, Waker};

    #[cfg(not(target_arch = "wasm32"))]
    #[test]
    fn screenshot_waits_for_geometry_added_after_a_previously_settled_frame() {
        use crate::art::geometry::GeometryReadiness;
        use crate::capture::{self, Capture};
        use bevy::render::view::screenshot::Screenshot;

        let mut app = App::new();
        app.add_plugins((
            MinimalPlugins,
            AssetPlugin::default(),
            SettlePlugin { fixed_clock: false },
        ))
        .init_asset::<StandardMaterial>()
        .insert_resource(State::new(ViewState::Ready))
        .insert_resource(Settle {
            pipelines_idle: true,
            complete_frames: SETTLE_FRAMES,
        })
        .add_systems(
            PostUpdate,
            |mut commands: Commands, mut added: Local<bool>| {
                if !*added {
                    *added = true;
                    commands.insert_resource(GeometryReadiness::default());
                }
            },
        );
        capture::install(
            &mut app,
            Capture {
                path: "late-new-geometry.png".into(),
                wait_frames: 1,
                taken: false,
                target: None,
            },
        );

        app.update();
        assert!(!app.world().resource::<Capture>().taken);
        assert!(!app.world().resource::<Settle>().settled());
        let mut screenshots = app.world_mut().query::<&Screenshot>();
        assert_eq!(screenshots.iter(app.world()).count(), 0);

        app.world_mut().remove_resource::<GeometryReadiness>();
        for _ in 0..SETTLE_FRAMES - 1 {
            app.update();
            assert!(!app.world().resource::<Capture>().taken);
        }
        app.update();
        assert!(app.world().resource::<Capture>().taken);
        assert_eq!(screenshots.iter(app.world()).count(), 1);
    }

    #[derive(Default)]
    struct Gate(Mutex<(bool, Vec<Waker>)>);

    impl Gate {
        async fn wait(&self) {
            std::future::poll_fn(|context| {
                let mut state = self.0.lock().unwrap();
                if state.0 {
                    Poll::Ready(())
                } else {
                    if !state.1.iter().any(|waker| waker.will_wake(context.waker())) {
                        state.1.push(context.waker().clone());
                    }
                    Poll::Pending
                }
            })
            .await;
        }

        fn release(&self) {
            let waiting = {
                let mut state = self.0.lock().unwrap();
                state.0 = true;
                std::mem::take(&mut state.1)
            };
            for waker in waiting {
                waker.wake();
            }
        }
    }

    #[derive(TypePath)]
    struct GatedLoader<A: Asset> {
        gate: Arc<Gate>,
        create: fn() -> A,
        extensions: &'static [&'static str],
    }

    impl<A: Asset> AssetLoader for GatedLoader<A> {
        type Asset = A;
        type Settings = ();
        type Error = std::io::Error;

        async fn load(
            &self,
            _reader: &mut dyn Reader,
            _settings: &(),
            _context: &mut LoadContext<'_>,
        ) -> Result<A, Self::Error> {
            self.gate.wait().await;
            Ok((self.create)())
        }

        fn extensions(&self) -> &[&str] {
            self.extensions
        }
    }

    struct Inputs {
        directory: std::path::PathBuf,
        gate: Arc<Gate>,
    }

    impl Drop for Inputs {
        fn drop(&mut self) {
            // Release waiting asset tasks even when an assertion fails.
            self.gate.release();
            let _ = std::fs::remove_dir_all(&self.directory);
        }
    }

    #[test]
    fn pending_retained_roots_and_hidden_textures_do_not_block_capture() {
        let inputs = Inputs {
            directory: std::env::temp_dir().join(format!(
                "thaw-settle-{}-{}",
                std::process::id(),
                std::time::SystemTime::now()
                    .duration_since(std::time::UNIX_EPOCH)
                    .unwrap()
                    .as_nanos()
            )),
            gate: Arc::default(),
        };
        std::fs::create_dir(&inputs.directory).unwrap();
        for file in ["pending.capture_world", "pending.capture_image"] {
            std::fs::write(inputs.directory.join(file), b"controlled reader").unwrap();
        }
        let mut app = App::new();
        app.add_plugins((
            MinimalPlugins,
            AssetPlugin {
                file_path: inputs.directory.to_str().unwrap().into(),
                ..default()
            },
        ))
        .init_asset::<WorldAsset>()
        .init_asset::<Image>()
        .init_asset::<StandardMaterial>()
        .register_asset_loader(GatedLoader {
            gate: inputs.gate.clone(),
            create: || WorldAsset::new(World::new()),
            extensions: &["capture_world"],
        })
        .register_asset_loader(GatedLoader {
            gate: inputs.gate.clone(),
            create: Image::default,
            extensions: &["capture_image"],
        })
        .insert_resource(Settle {
            pipelines_idle: true,
            complete_frames: 0,
        });
        app.finish();
        app.cleanup();
        let server = app.world().resource::<AssetServer>();
        let scene: Handle<WorldAsset> = server.load("pending.capture_world");
        let image: Handle<Image> = server.load("pending.capture_image");
        for _ in 0..100 {
            app.update();
            let server = app.world().resource::<AssetServer>();
            if [scene.id().untyped(), image.id().untyped()]
                .into_iter()
                .all(|id| server.get_load_state(id).is_some_and(|s| s.is_loading()))
            {
                break;
            }
            std::thread::sleep(Duration::from_millis(5));
        }
        let server = app.world().resource::<AssetServer>();
        assert!(server.get_load_state(scene.id()).unwrap().is_loading());
        assert!(server.get_load_state(image.id()).unwrap().is_loading());
        let root = app.world_mut().spawn(WorldAssetRoot(scene.clone())).id();
        let accumulate = |app: &mut App| {
            app.world_mut().resource_mut::<Settle>().complete_frames = 10;
            app.world_mut().run_system_once(update_settle).unwrap();
            app.world().resource::<Settle>().complete_frames
        };
        // Ordinary loading roots retain the existing capture protection.
        assert_eq!(accumulate(&mut app), 0);
        app.world_mut()
            .entity_mut(root)
            .insert(crate::art::presentation::StructureVariant);
        assert_eq!(accumulate(&mut app), 11);
        let material = app
            .world_mut()
            .resource_mut::<Assets<StandardMaterial>>()
            .add(StandardMaterial {
                base_color_texture: Some(image.clone()),
                ..default()
            });
        let mesh = app
            .world_mut()
            .spawn((MeshMaterial3d(material), InheritedVisibility::HIDDEN))
            .id();
        assert_eq!(accumulate(&mut app), 11);
        app.world_mut()
            .entity_mut(mesh)
            .insert(InheritedVisibility::VISIBLE);
        assert_eq!(accumulate(&mut app), 0);
        app.world_mut()
            .entity_mut(mesh)
            .insert(InheritedVisibility::HIDDEN);
        assert_eq!(accumulate(&mut app), 11);
        inputs.gate.release();
        for _ in 0..100 {
            app.update();
            let server = app.world().resource::<AssetServer>();
            if server.is_loaded_with_dependencies(scene.id())
                && server.is_loaded_with_dependencies(image.id())
            {
                break;
            }
            std::thread::sleep(Duration::from_millis(5));
        }
        let server = app.world().resource::<AssetServer>();
        assert!(server.is_loaded_with_dependencies(scene.id()));
        assert!(server.is_loaded_with_dependencies(image.id()));
        app.world_mut()
            .entity_mut(root)
            .remove::<crate::art::presentation::StructureVariant>();
        app.world_mut()
            .entity_mut(mesh)
            .insert(InheritedVisibility::VISIBLE);
        assert_eq!(accumulate(&mut app), 11);
    }
}
