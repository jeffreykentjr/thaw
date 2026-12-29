//! Station effects from the kit's named anchors (`thaw_station.glb`): the
//! condenser stack's steam column and the plant exhaust, the Process beat's
//! puff and window brightening, and the airlock door the Deposit beat
//! lands on. The anchors are empty glTF nodes, found by name once the
//! station scene has spawned; until then nothing here draws.
//!
//! Everything reads only public station state: the outpost zone's fog
//! state and the power flag, as the station lights do.

use bevy::gltf::GltfMaterialName;
use bevy::prelude::*;

use crate::overlay_fog::FogView;
use crate::playback::Playback;
use crate::replay::ReplayRes;

use super::atlas;
use super::particles::{FxBuffer, Particle, hash3, stream};
use super::{FxClock, steam_color};

/// The window material's name in the kit.
const WINDOWS: &str = "station_windows";

/// Separate the kit's bright window edges from the adjacent station shell
/// by one depth-bias unit. Their near-coincident MSAA samples can otherwise
/// alternate between shell and window depth and amplify through bloom.
/// Asset ownership matters: a presentation pack may reuse the material name.
pub(super) fn prepare_window_depth(
    server: Res<AssetServer>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    named: Query<(&GltfMaterialName, &MeshMaterial3d<StandardMaterial>)>,
) {
    for (name, handle) in &named {
        if name.0 != WINDOWS {
            continue;
        }
        let Some(path) = server.get_path(handle.0.id()) else {
            continue;
        };
        if path.source().as_str() != Some("embedded")
            || path.path() != std::path::Path::new("mesh/thaw_station.glb")
        {
            continue;
        }
        if materials
            .get(&handle.0)
            .is_some_and(|material| material.depth_bias != 1.0)
            && let Some(mut material) = materials.get_mut(&handle.0)
        {
            material.depth_bias = 1.0;
        }
    }
}

/// World positions of the kit's effect anchors, refreshed every frame.
#[derive(Resource, Default, Clone)]
pub struct StationAnchors {
    pub stack_top: Option<Vec3>,
    pub exhaust_plant: Option<Vec3>,
    pub exhaust_hab: Option<Vec3>,
    pub door: Option<Vec3>,
    /// Validated surface targets of an optional loaded presentation panel.
    pub service: Option<crate::art::station_service::Targets>,
    entities: Vec<(Entity, &'static str)>,
}

impl StationAnchors {
    /// Use a measured triangle on the airlock's lit control port. The loaded door
    /// anchor carries the scene's actual translation, including terrain.
    pub(crate) fn work_panel(&self) -> Option<Vec3> {
        use crate::art::work_surface::{STATION_DOOR, STATION_PANEL};
        self.door
            .map(|door| door + Vec3::from_array(STATION_PANEL) - Vec3::from_array(STATION_DOOR))
    }
}

/// How bright the station windows are relative to their authored glow,
/// written by the Process beat (1 at rest); how far they flush red for a
/// hit on the station (0 at rest); the gain with the heat down
/// (`COLD_GAIN`, 1 with heat); and the power, 1 with it and 0 without.
#[derive(Resource)]
pub struct WindowBoost(pub f32, pub f32, pub f32, pub f32);

impl Default for WindowBoost {
    fn default() -> Self {
        WindowBoost(1.0, 0.0, 1.0, 1.0)
    }
}

/// What a window shows: the paint of its panes and doors, and their glow.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
struct Panes {
    paint: LinearRgba,
    glow: LinearRgba,
}

impl Panes {
    fn of(material: &StandardMaterial) -> Self {
        Panes {
            paint: material.base_color.to_linear(),
            glow: material.emissive,
        }
    }

    /// Lit as `boost` says. Without power the panes are black, with a faint
    /// steady red over them from the emergency lights inside.
    fn lit(self, boost: &WindowBoost) -> Self {
        const PAINT: Vec3 = Vec3::splat(0.001);
        const GLOW: Vec3 = Vec3::new(0.16, 0.008, 0.004);
        let to = |a: LinearRgba, dark: Vec3| {
            LinearRgba::from_vec3(dark.lerp(a.to_vec3(), boost.3)).with_alpha(a.alpha)
        };
        // With power the authored values pass through untouched.
        if boost.3 >= 1.0 {
            return Panes {
                glow: boosted(self.glow, boost),
                ..self
            };
        }
        // Nothing is processed without power, so no work brightens a flicker.
        let idle = WindowBoost(1.0, boost.1, boost.2, boost.3);
        Panes {
            paint: to(self.paint, PAINT),
            glow: to(boosted(self.glow, &idle), GLOW),
        }
    }

    fn write(self, material: &mut StandardMaterial) {
        material.base_color = self.paint.into();
        material.emissive = self.glow;
    }
}

/// The window material, the panes it had before the boost and those this
/// module last wrote.
#[derive(Resource, Default)]
pub(super) struct WindowMaterial {
    handle: Option<Handle<StandardMaterial>>,
    base: Panes,
    written: Panes,
}

/// Each optional window has a private asset before effects write its glow.
/// glTF instances can share the original handle with unrelated scenes.
#[derive(Component, Clone)]
pub(super) struct OwnedWindow {
    source: Handle<StandardMaterial>,
    private: Handle<StandardMaterial>,
    base: Panes,
    written: Panes,
}

#[allow(clippy::type_complexity)]
pub(super) fn isolate_windows(
    mut commands: Commands,
    replay: Res<ReplayRes>,
    roots: Query<(), With<crate::art::station_layout::LayoutRoot>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    mut parts: Query<(
        Entity,
        Option<&GltfMaterialName>,
        &mut MeshMaterial3d<StandardMaterial>,
        Option<&OwnedWindow>,
    )>,
) {
    if roots.is_empty() {
        return;
    }
    let layout = crate::art::station_layout::inputs(&replay);
    let references: Vec<_> = parts.iter().map(|(e, _, m, _)| (e, m.0.id())).collect();
    for (entity, name, mut material, owned) in &mut parts {
        let selected = layout.as_ref().is_some_and(|layout| layout.owns(entity))
            && name.is_some_and(|name| matches!(name.0.as_str(), WINDOWS | "window glow"));
        if !selected {
            if let Some(owned) = owned {
                if material.0 == owned.private {
                    material.0 = owned.source.clone();
                }
                commands.entity(entity).remove::<OwnedWindow>();
            }
            continue;
        }
        if let Some(owned) = owned
            && material.0 == owned.private
            && !references
                .iter()
                .any(|(e, id)| *e != entity && *id == owned.private.id())
        {
            continue;
        }
        let Some(mut clone) = materials.get(&material.0).cloned() else {
            continue;
        };
        let source = if let Some(owned) = owned.filter(|owned| material.0 == owned.private) {
            // A foreign instance acquired our private handle. Fork again,
            // retaining the authored base instead of multiplying a prior pulse.
            if Panes::of(&clone) == owned.written {
                owned.base.write(&mut clone);
            }
            owned.source.clone()
        } else {
            material.0.clone()
        };
        let base = Panes::of(&clone);
        let private = materials.add(clone);
        material.0 = private.clone();
        commands.entity(entity).insert(OwnedWindow {
            source,
            private,
            base,
            written: base,
        });
    }
}

const ANCHORS: [&str; 4] = [
    "fx_stack_top",
    "fx_exhaust_plant",
    "fx_exhaust_hab",
    "fx_door",
];

pub(crate) fn find_anchors(
    mut anchors: ResMut<StationAnchors>,
    named: Query<(Entity, &Name), Added<Name>>,
    transforms: Query<&GlobalTransform>,
) {
    for (entity, name) in &named {
        if let Some(anchor) = ANCHORS.iter().find(|a| name.as_str() == **a) {
            anchors.entities.retain(|(_, n)| n != anchor);
            anchors.entities.push((entity, anchor));
        }
    }
    let mut found = StationAnchors {
        entities: std::mem::take(&mut anchors.entities),
        service: anchors.service.take(),
        ..default()
    };
    found
        .entities
        .retain(|(entity, _)| transforms.get(*entity).is_ok());
    for (entity, name) in &found.entities {
        let Ok(t) = transforms.get(*entity) else {
            continue;
        };
        let at = Some(t.translation());
        match *name {
            "fx_stack_top" => found.stack_top = at,
            "fx_exhaust_plant" => found.exhaust_plant = at,
            "fx_exhaust_hab" => found.exhaust_hab = at,
            _ => found.door = at,
        }
    }
    *anchors = found;
}

/// Whether this view may show the station's own effects, and whether the
/// station has power.
fn station_state(replay: &ReplayRes, fog: &FogView, tick: f32) -> (bool, bool) {
    let Some(outpost) = replay.map.zones.iter().find(|z| z.is_outpost) else {
        return (false, false);
    };
    let known = crate::art::regions::region_known(fog, outpost.id);
    let powered = replay
        .try_frame(tick)
        .is_some_and(|frame| frame.power_ok != Some(false));
    (known, powered)
}

/// Whether the station's thermal system works at `tick`. Subsystem status
/// is public station state that every observation carries: a seat reads
/// its own observation, any other view the stream; a source without it
/// (an old recording) counts as working.
pub fn thermal_up(
    replay: &ReplayRes,
    seat_frames: Option<&crate::seat::SeatFrames>,
    tick: f32,
) -> bool {
    let fog = FogView::default();
    crate::worldstate::View::new(replay, seat_frames, &fog).thermal_up(tick)
}

/// The windows' gain with the heat down: dimmer, short of the dark of a
/// power loss.
pub const COLD_GAIN: f32 = 0.22;

/// The condenser stack's steady steam column, and a thinner exhaust from
/// the plant, while the station has power: puffs up to 0.77 su, about 90 px
/// at the follow camera, with added light on the sun side.
#[allow(clippy::too_many_arguments)]
pub(super) fn station_steam(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat_frames: Option<Res<crate::seat::SeatFrames>>,
    clock: Res<FxClock>,
    anchors: Res<StationAnchors>,
    mut buffer: ResMut<FxBuffer>,
) {
    if clock.fast {
        return;
    }
    let (known, powered) = station_state(&replay, &fog, pb.tick);
    if !known || !powered {
        return;
    }
    // The stack is the heat plant's: with the thermal system down it
    // stands cold, and only the plant's exhaust keeps going.
    let heated = thermal_up(&replay, seat_frames.as_deref(), pb.tick);
    // A thin steady trickle from the stack and the plant exhaust; the
    // Process puff (`process_puffs`) is the event.
    for (origin, rate, seed) in [
        (anchors.stack_top.filter(|_| heated), 2.5, 0x51a7_u32),
        (anchors.exhaust_plant, 2.0, 0x9e1d_u32),
    ] {
        let Some(origin) = origin else {
            continue;
        };
        stream(rate, 2.0, clock.t + hash3(seed, 0, 0) * 10.0, |i, age| {
            let lateral = Vec2::new(hash3(seed, i, 1) - 0.5, hash3(seed, i, 2) - 0.5) * 1.5;
            // The hot jet rises almost vertically before it cools. Let the
            // crosswind peel the plume away in soft, widening curls.
            let curl = (clock.t * 2.1 - age * 4.9).sin() * age;
            let drift = WIND_DRIFT * age * (0.28 + 1.25 * age)
                + Vec2::new(-2.0, 4.0) * curl
                + lateral * (0.55 + 1.8 * age);
            let offset = Vec3::new(drift.x, 1.32 * SU * age.powf(0.72), drift.y);
            let alpha = 0.37 * (age * 6.0).min(1.0) * (1.0 - age);
            // A little added light on the sun side, so the trickle reads
            // brighter than the snow behind it rather than as a grey smudge
            // over it.
            let across = Vec2::new(offset.x, offset.z).normalize_or_zero();
            let toward = Vec2::new(clock.sun.x, clock.sun.z).normalize_or_zero();
            let lit = (0.5 + 0.5 * across.dot(toward)).clamp(0.0, 1.0);
            buffer.particles.push(
                Particle::new(
                    origin + offset,
                    (0.21 + 0.56 * age) * SU,
                    steam_color(offset, clock.sun).with_alpha(alpha),
                    atlas::smoke(age),
                )
                .glow(0.6 * lit)
                .spin(hash3(seed, i, 3) * 6.0 + age),
            );
        });
    }
}

/// One scientist height, in world units.
const SU: f32 = 18.6;
/// How far a stack puff drifts with the wind over its life.
const WIND_DRIFT: Vec2 = Vec2::new(14.0, 6.0);

/// One Process puff from the stack, `since` seconds after the Process event:
/// 18 soft quads born over 600 ms, each living 1.2-2 s, growing from 0.3 to
/// 1 su (about 110 px at the follow camera) and rising 1.5 su with a wind
/// drift, alpha .55 falling to 0, with added light on the sun side so it
/// reads as a bright burst over the thin idle trickle. `fade` scales it out
/// when a newer puff takes over.
pub fn process_puff(buffer: &mut FxBuffer, seed: u32, since: f32, top: Vec3, sun: Vec3, fade: f32) {
    const QUADS: u32 = 18;
    const BIRTHS: f32 = 0.6;
    let toward = Vec2::new(sun.x, sun.z).normalize_or_zero();
    for i in 0..QUADS {
        let born = BIRTHS * i as f32 / QUADS as f32;
        let life = 1.2 + 0.8 * hash3(seed, i, 1);
        let age = (since - born) / life;
        if !(0.0..1.0).contains(&age) {
            continue;
        }
        let lateral = Vec2::new(hash3(seed, i, 2) - 0.5, hash3(seed, i, 3) - 0.5) * 0.4 * SU;
        let offset = Vec3::new(
            lateral.x + WIND_DRIFT.x * age,
            1.5 * SU * (1.0 - (1.0 - age) * (1.0 - age)),
            lateral.y + WIND_DRIFT.y * age,
        );
        let alpha = 0.55 * (age * 8.0).min(1.0) * (1.0 - age) * fade;
        let lit = (0.5
            + 0.5
                * Vec2::new(offset.x, offset.z)
                    .normalize_or_zero()
                    .dot(toward))
        .clamp(0.0, 1.0);
        buffer.particles.push(
            Particle::new(
                top + offset,
                (0.3 + 0.7 * age) * SU,
                steam_color(offset, sun).with_alpha(alpha),
                atlas::smoke(age),
            )
            .glow(0.6 * lit)
            .spin(hash3(seed, i, 4) * 6.0 + age),
        );
    }
}

/// How long an older puff takes to clear once a newer one starts.
const PUFF_RETIRE: f32 = 0.4;

/// The puffs to draw from Process events (tick, scientist), newest first:
/// one per tick, the lowest scientist index seeding it, each with the tick
/// of the next newer puff, if there is one.
fn puffs(events: &[(u64, usize)]) -> Vec<(u64, usize, Option<u64>)> {
    let mut out: Vec<(u64, usize, Option<u64>)> = Vec::new();
    for &(tick, k) in events {
        match out.iter_mut().find(|p| p.0 == tick) {
            Some(same) => same.1 = same.1.min(k),
            None => out.push((tick, k, None)),
        }
    }
    out.sort_by_key(|p| std::cmp::Reverse(p.0));
    for n in 1..out.len() {
        out[n].2 = Some(out[n - 1].0);
    }
    out
}

/// A stack puff for each successful observed Process output in the last 2.6 s, while the
/// station is known to this view. Scientists processing on the same tick
/// share one puff, and a newer puff retires the older ones over
/// `PUFF_RETIRE`, so a run of Process events reads as separate puffs rather
/// than piling into a standing cloud over the station.
pub(super) fn process_puffs(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    clock: Res<FxClock>,
    anchors: Res<StationAnchors>,
    mut buffer: ResMut<FxBuffer>,
) {
    if clock.fast {
        return;
    }
    let (known, _) = station_state(&replay, &fog, pb.tick);
    let (Some(top), true) = (anchors.stack_top, known) else {
        return;
    };
    let Some(table) = replay.table::<super::beats::BeatTable>() else {
        return;
    };
    let outpost = replay.map.zones.iter().find(|z| z.is_outpost).map(|z| z.id);
    let window = 2.6 * clock.rate;
    let events: Vec<(u64, usize)> = table
        .recent(super::beats::BeatKind::Process, pb.tick, window)
        .filter(|(_, event)| event.result && event.zone.is_some() && event.zone == outpost)
        .map(|(k, event)| (event.event_tick, k))
        .collect();
    for (tick, k, newer) in puffs(&events) {
        let since = (pb.tick - tick as f32) / clock.rate;
        let fade = newer.map_or(1.0, |n| {
            let after = (pb.tick - n as f32) / clock.rate;
            1.0 - (after / PUFF_RETIRE).clamp(0.0, 1.0)
        });
        if fade <= 0.0 {
            continue;
        }
        let seed = tick as u32 ^ (k as u32).wrapping_mul(0x2c1b_3c6d);
        process_puff(&mut buffer, seed, since, top, clock.sun, fade);
    }
}

/// Light the window material for the Process beat, the heat and the power.
/// The look may rewrite it (at load or on a look change); a value this
/// module did not write becomes the new base.
#[allow(clippy::type_complexity)]
pub(super) fn boost_windows(
    boost: Res<WindowBoost>,
    mut state: ResMut<WindowMaterial>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    replay: Res<ReplayRes>,
    roots: Query<(), With<crate::art::station_layout::LayoutRoot>>,
    mut named: Query<(
        Entity,
        &GltfMaterialName,
        &MeshMaterial3d<StandardMaterial>,
        Option<&mut OwnedWindow>,
    )>,
) {
    if crate::art::presentation::station_layout().is_some() || !roots.is_empty() {
        state.handle = None;
        let Some(layout) = crate::art::station_layout::inputs(&replay) else {
            return;
        };
        for (entity, _, material, owned) in &mut named {
            let Some(mut owned) = owned else { continue };
            if !layout.owns(entity) || material.0 != owned.private {
                continue;
            }
            let Some(current) = materials.get(&material.0).map(Panes::of) else {
                continue;
            };
            if current != owned.written {
                owned.base = current;
            }
            let want = owned.base.lit(&boost);
            if want != current {
                want.write(&mut materials.get_mut(&material.0).unwrap());
            }
            owned.written = want;
        }
        return;
    }
    if state.handle.is_none() {
        state.handle = named
            .iter()
            .find(|(_, name, _, _)| name.0 == WINDOWS)
            .map(|(_, _, m, _)| m.0.clone());
    }
    let Some(handle) = state.handle.clone() else {
        return;
    };
    let Some(current) = materials.get(&handle).map(Panes::of) else {
        return;
    };
    if current != state.written {
        state.base = current;
    }
    let want = state.base.lit(&boost);
    if want != current
        && let Some(mut m) = materials.get_mut(&handle)
    {
        want.write(&mut m);
    }
    state.written = want;
}

fn boosted(b: LinearRgba, boost: &WindowBoost) -> LinearRgba {
    // The boost lifts red fully, green by half and blue not at all, so a
    // brighter window stays amber instead of washing toward cream in the
    // tonemapper; the pulse reads mostly as a wider warm bloom.
    let k = boost.0 - 1.0;
    let hot = LinearRgba::new(
        b.red * (1.0 + k),
        b.green * (1.0 + 0.5 * k),
        b.blue,
        b.alpha,
    );
    // A hit flushes the windows red at the same brightness.
    let red = LinearRgba::new(
        hot.red.max(hot.green),
        hot.green * 0.12,
        hot.blue * 0.1,
        b.alpha,
    );
    let lit = hot.mix(&red, boost.1.clamp(0.0, 1.0));
    let g = boost.2;
    LinearRgba::new(lit.red * g, lit.green * g, lit.blue * g, lit.alpha)
}

/// Peak window glow for a Process beat, relative to the authored glow.
pub const PROCESS_PEAK: f32 = 3.0;

/// The window boost over a Process beat, `since` seconds after it starts:
/// a pulse to `PROCESS_PEAK` and back over 600 ms (art bible section 8:
/// smoothstep in over 150 ms, a 250 ms hold, smoothstep out over 200 ms).
/// The windows sit high on the tonemapper's shoulder, so a peak this far
/// above the authored glow is what reads on screen as a clear brightening.
pub fn process_boost(since: f32) -> f32 {
    const RISE: f32 = 0.15;
    const HOLD: f32 = 0.4;
    const FALL: f32 = 0.2;
    let smooth = |x: f32| {
        let x = x.clamp(0.0, 1.0);
        x * x * (3.0 - 2.0 * x)
    };
    let w = if since < 0.0 {
        0.0
    } else if since < RISE {
        smooth(since / RISE)
    } else if since < HOLD {
        1.0
    } else {
        1.0 - smooth((since - HOLD) / FALL)
    };
    1.0 + (PROCESS_PEAK - 1.0) * w
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn loaded_optional_windows_pulse_without_mutating_foreign_shared_instances() {
        use crate::art::station_layout;
        let mut app = station_layout::tests::candidate_app();
        let layout = station_layout::tests::wait(&mut app);
        let (owner, source) = {
            let world = app.world_mut();
            world
                .query::<(Entity, &GltfMaterialName, &MeshMaterial3d<StandardMaterial>)>()
                .iter(world)
                .find(|(e, name, _)| layout.owns(*e) && name.0 == "window glow")
                .map(|(e, _, m)| (e, m.0.clone()))
                .expect("actual GLB supplies owned window glow")
        };
        let base = app
            .world()
            .resource::<Assets<StandardMaterial>>()
            .get(&source)
            .unwrap()
            .emissive;
        let draw_mesh = app.world().get::<Mesh3d>(owner).unwrap().clone();
        let foreign = app
            .world_mut()
            .spawn((
                GltfMaterialName("window glow".into()),
                MeshMaterial3d(source.clone()),
                draw_mesh.clone(),
                Transform::IDENTITY,
                GlobalTransform::IDENTITY,
                Visibility::Inherited,
            ))
            .id();
        let different = app
            .world_mut()
            .resource_mut::<Assets<StandardMaterial>>()
            .add(StandardMaterial {
                emissive: LinearRgba::new(0.2, 0.3, 0.4, 1.0),
                ..default()
            });
        app.world_mut().spawn((
            GltfMaterialName("window glow".into()),
            MeshMaterial3d(different.clone()),
            draw_mesh.clone(),
            Transform::IDENTITY,
            GlobalTransform::IDENTITY,
            Visibility::Inherited,
        ));
        app.init_resource::<WindowMaterial>()
            .insert_resource(WindowBoost(3.0, 0.0, 1.0, 1.0))
            .add_systems(
                Update,
                (isolate_windows, boost_windows)
                    .chain()
                    .after(station_layout::update_layout),
            );
        app.update();
        let private = app
            .world()
            .get::<MeshMaterial3d<StandardMaterial>>(owner)
            .unwrap()
            .0
            .clone();
        assert_ne!(private, source);
        let assets = app.world().resource::<Assets<StandardMaterial>>();
        assert_eq!(
            assets.get(&private).unwrap().emissive,
            boosted(base, &WindowBoost(3.0, 0.0, 1.0, 1.0))
        );
        assert_eq!(assets.get(&source).unwrap().emissive, base);
        assert_eq!(
            assets.get(&different).unwrap().emissive,
            LinearRgba::new(0.2, 0.3, 0.4, 1.0)
        );
        assert_eq!(
            app.world()
                .get::<MeshMaterial3d<StandardMaterial>>(foreign)
                .unwrap()
                .0,
            source
        );

        // Even a foreign instance copying an already-private handle cannot
        // receive subsequent camp pulses. Ownership is a draw entity property.
        let prior = assets.get(&private).unwrap().emissive;
        let private_foreign = app
            .world_mut()
            .spawn((
                MeshMaterial3d(private.clone()),
                draw_mesh,
                Transform::IDENTITY,
                GlobalTransform::IDENTITY,
                Visibility::Inherited,
            ))
            .id();
        app.world_mut().resource_mut::<WindowBoost>().0 = 1.5;
        app.update();
        let fork = app
            .world()
            .get::<MeshMaterial3d<StandardMaterial>>(owner)
            .unwrap()
            .0
            .clone();
        assert_ne!(fork, private);
        let assets = app.world().resource::<Assets<StandardMaterial>>();
        assert_eq!(assets.get(&private).unwrap().emissive, prior);
        assert_eq!(
            assets.get(&fork).unwrap().emissive,
            boosted(base, &WindowBoost(1.5, 0.0, 1.0, 1.0))
        );
        assert_eq!(
            app.world()
                .get::<MeshMaterial3d<StandardMaterial>>(private_foreign)
                .unwrap()
                .0,
            private
        );

        let mesh = app.world().get::<Mesh3d>(owner).unwrap().0.clone();
        let removed = app
            .world_mut()
            .resource_mut::<Assets<Mesh>>()
            .remove(mesh.id())
            .unwrap();
        app.update();
        assert!(station_layout::inputs(app.world().resource::<ReplayRes>()).is_none());
        assert_eq!(
            app.world()
                .get::<MeshMaterial3d<StandardMaterial>>(owner)
                .unwrap()
                .0,
            source
        );
        assert!(app.world().get::<OwnedWindow>(owner).is_none());
        assert_eq!(
            app.world()
                .resource::<Assets<StandardMaterial>>()
                .get(&source)
                .unwrap()
                .emissive,
            base
        );
        app.world_mut()
            .resource_mut::<Assets<Mesh>>()
            .insert(mesh.id(), removed)
            .unwrap();
        station_layout::tests::wait(&mut app);
        assert!(app.world().get::<OwnedWindow>(owner).is_some());
    }

    #[test]
    fn compact_station_keeps_its_existing_named_material_boost() {
        let mut app = App::new();
        app.init_resource::<Assets<StandardMaterial>>()
            .init_resource::<WindowMaterial>()
            .insert_resource(WindowBoost(2.0, 0.0, 1.0, 1.0))
            .insert_resource(ReplayRes(
                crate::replay::Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap(),
            ));
        let base = LinearRgba::new(0.5, 0.4, 0.3, 1.0);
        let handle = app
            .world_mut()
            .resource_mut::<Assets<StandardMaterial>>()
            .add(StandardMaterial {
                emissive: base,
                ..default()
            });
        app.world_mut().spawn((
            GltfMaterialName(WINDOWS.into()),
            MeshMaterial3d(handle.clone()),
        ));
        use bevy::ecs::system::RunSystemOnce;
        app.world_mut().run_system_once(boost_windows).unwrap();
        assert_eq!(
            app.world()
                .resource::<Assets<StandardMaterial>>()
                .get(&handle)
                .unwrap()
                .emissive,
            boosted(base, &WindowBoost(2.0, 0.0, 1.0, 1.0))
        );
    }

    #[test]
    fn the_window_boost_rises_holds_and_returns() {
        assert_eq!(process_boost(-0.1), 1.0);
        assert!((process_boost(0.15) - PROCESS_PEAK).abs() < 1e-5);
        assert!((process_boost(0.35) - PROCESS_PEAK).abs() < 1e-5);
        assert!(process_boost(0.5) < PROCESS_PEAK && process_boost(0.5) > 1.0);
        assert!((process_boost(0.6) - 1.0).abs() < 1e-5);
        assert_eq!(process_boost(2.0), 1.0);
    }
}

/// How long a hit on the station keeps its telegraph up, and how long its
/// window flicker lasts, in seconds.
const HIT_HOLD: f32 = 1.5;
const FLICKER: f32 = 0.15;
/// The station footprint's radius (5.37 su across).
const FOOTPRINT: f32 = 5.37 * 18.6 / 2.0;

/// The station's integrity steps: a flicker marks each 10-point step down.
const STEP: f32 = 10.0;

/// The station's recent damage, from frames at or before `tick` only: the
/// last tick its integrity fell, and the last tick it crossed a
/// `STEP`-point mark, each within `window` ticks.
pub fn recent_hits(replay: &ReplayRes, tick: f32, window: f32) -> (Option<u64>, Option<u64>) {
    if replay.frames.is_empty() {
        return (None, None);
    }
    let a = replay.sample(tick).a;
    let frames = &replay.frames[..=a];
    let (mut fell, mut stepped) = (None, None);
    for pair in frames.windows(2).rev() {
        let (before, after) = (&pair[0], &pair[1]);
        if (after.tick as f32) < tick - window || (fell.is_some() && stepped.is_some()) {
            break;
        }
        if let (Some(b), Some(c)) = (before.base_health, after.base_health)
            && c < b - 1e-3
        {
            fell = fell.or(Some(after.tick));
            if (c / STEP).floor() < (b / STEP).floor() {
                stepped = stepped.or(Some(after.tick));
            }
        }
    }
    (fell, stepped)
}

/// The Threat beat for the station (art bible section 8): while its
/// integrity is falling, an amber ring around the station footprint that
/// turns red as integrity runs low, and a short red flush of the windows on
/// every 10-point step down. The station's health is public, and only past frames count.
#[allow(clippy::too_many_arguments)]
pub(super) fn station_threat(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    fog: Res<FogView>,
    seat_frames: Option<Res<crate::seat::SeatFrames>>,
    clock: Res<FxClock>,
    mut windows: ResMut<WindowBoost>,
    mut buffer: ResMut<FxBuffer>,
) {
    windows.1 = 0.0;
    windows.2 = if thermal_up(&replay, seat_frames.as_deref(), pb.tick) {
        1.0
    } else {
        COLD_GAIN
    };
    windows.3 = power_gain(&replay, pb.tick);
    let (known, _) = station_state(&replay, &fog, pb.tick);
    let Some(outpost) = replay.map.zones.iter().find(|z| z.is_outpost) else {
        return;
    };
    if !known {
        return;
    }
    let window = HIT_HOLD * clock.rate;
    let (fell, stepped) = recent_hits(&replay, pb.tick, window);
    let Some(last) = fell else {
        return;
    };
    let since = (pb.tick - last as f32) / clock.rate;
    let since_step = stepped.map(|step| (pb.tick - step as f32) / clock.rate);
    if let Some(t) = since_step
        && t < FLICKER
    {
        windows.1 = 1.0 - t / FLICKER;
    }
    let integrity = replay
        .try_frame(pb.tick)
        .and_then(|f| f.base_health)
        .map_or(1.0, |h| h / replay.episode.initial_integrity.max(1e-6));
    let danger = (1.0 - integrity).clamp(0.0, 1.0);
    let fade = (1.0 - since / HIT_HOLD).clamp(0.0, 1.0);
    // A slow 1.2 s pulse on the rim's alpha (.45 to .75); each 10-point
    // loss flashes it red for 200 ms.
    let pulse = 0.5 + 0.5 * (clock.t * std::f32::consts::TAU / 1.2).sin();
    let flash = since_step.map_or(0.0, |t| (1.0 - t / RIM_FLASH).clamp(0.0, 1.0));
    let color = super::decals::threat_color(danger)
        .to_linear()
        .mix(&super::decals::threat_color(1.0).to_linear(), flash);
    buffer.decals.push(super::particles::Decal {
        rotation: clock.t * 0.2,
        glow: 0.3,
        ..super::particles::Decal::new(
            Vec2::new(outpost.x, outpost.y),
            FOOTPRINT,
            (color * 1.4).with_alpha(RIM_ALPHA * fade * (0.6 + 0.4 * pulse)),
            super::atlas::THREAT_ZONE,
        )
    });
}

/// The telegraph rim's peak alpha; the atlas fill under it is a fifth of
/// that (about .15).
const RIM_ALPHA: f32 = 0.75;
/// How long a 10-point loss flashes the rim red, in seconds.
const RIM_FLASH: f32 = 0.2;

/// The station windows' gain from its power: 1 with power, .15 once the
/// station goes dark, with a 400 ms two-step flicker at each change. Power
/// is public station state, and only past frames count.
pub fn power_gain(replay: &ReplayRes, tick: f32) -> f32 {
    const DARK: f32 = 0.0;
    // Relit for a moment as it fails, which is not power back (`Panes::lit`).
    const FAILING: f32 = 0.95;
    const FLICKER_S: f32 = 0.4;
    if replay.frames.is_empty() {
        return 1.0;
    }
    let a = replay.sample(tick).a;
    let frames = &replay.frames[..=a];
    let now = frames[a].power_ok != Some(false);
    // When the power last changed.
    let changed = frames
        .windows(2)
        .rev()
        .find(|p| (p[0].power_ok != Some(false)) != (p[1].power_ok != Some(false)))
        .map(|p| p[1].tick);
    let settled = if now { 1.0 } else { DARK };
    let Some(at) = changed else {
        return settled;
    };
    let since = (tick - at as f32) / super::tick_rate(&replay.episode);
    if !(0.0..FLICKER_S).contains(&since) {
        return settled;
    }
    // Two steps: the new level, back to the old one, then the new level.
    let old = if now { DARK } else { FAILING };
    let step = (since / (FLICKER_S / 4.0)) as u32;
    if step == 1 { old } else { settled }
}

#[cfg(test)]
mod hit_tests {
    use super::*;
    use crate::replay::{Frame, Replay};

    #[test]
    fn hits_come_only_from_past_frames() {
        let mut replay = Replay::default();
        for (tick, health) in [
            (0u64, 98.0),
            (60, 98.0),
            (120, 95.0),
            (180, 88.0),
            (240, 86.0),
        ] {
            replay.frames.push(Frame {
                tick,
                base_health: Some(health),
                ..default()
            });
        }
        let replay = ReplayRes(replay);
        // 98 to 95 falls but crosses no 10-point mark.
        assert_eq!(recent_hits(&replay, 150.0, 180.0), (Some(120), None));
        // 95 to 88 crosses 90; the fall at 240 is still in the future.
        assert_eq!(recent_hits(&replay, 200.0, 180.0), (Some(180), Some(180)));
        assert_eq!(recent_hits(&replay, 250.0, 180.0), (Some(240), Some(180)));
        assert_eq!(recent_hits(&replay, 100.0, 180.0), (None, None));
    }
}

#[cfg(test)]
mod depth_tests {
    use super::*;
    use bevy::asset::io::embedded::EmbeddedAssetRegistry;
    use bevy::gltf::Gltf;

    #[test]
    fn loaded_station_windows_get_stable_depth_without_changing_other_materials_or_glow() {
        let mut app = App::new();
        app.register_asset_source(
            "pack",
            bevy::asset::io::AssetSourceBuilder::platform_default(
                &format!("{}/assets", env!("CARGO_MANIFEST_DIR")),
                None,
            ),
        );
        // Keep the real PBR glTF conversion and asset dependencies, with
        // rendering and window creation disabled for this CPU fixture.
        app.add_plugins(AssetPlugin::default())
            .init_asset::<bevy::shader::Shader>()
            .init_asset_loader::<bevy::shader::ShaderLoader>()
            .insert_resource(bevy::image::CompressedImageFormatSupport(
                bevy::image::CompressedImageFormats::empty(),
            ))
            .add_plugins(
                DefaultPlugins
                    .build()
                    .disable::<bevy::render::RenderPlugin>()
                    .disable::<bevy::winit::WinitPlugin>()
                    .disable::<AssetPlugin>()
                    .set(WindowPlugin {
                        primary_window: None,
                        exit_condition: bevy::window::ExitCondition::DontExit,
                        ..default()
                    }),
            )
            .add_systems(Update, prepare_window_depth);
        app.world()
            .resource::<EmbeddedAssetRegistry>()
            .insert_asset(
                std::path::PathBuf::from("assets/mesh/thaw_station.glb"),
                std::path::Path::new("mesh/thaw_station.glb"),
                include_bytes!("../../assets/mesh/thaw_station.glb").as_slice(),
            );
        app.finish();
        app.cleanup();
        let server = app.world().resource::<AssetServer>();
        let canonical: Handle<Gltf> = server.load("embedded://mesh/thaw_station.glb");
        let foreign: Handle<Gltf> = server.load("pack://mesh/thaw_station.glb");
        // The kit decodes a 2k atlas twice here in an unoptimized test
        // build: about 2.4 s on an idle machine, far more on a busy one.
        let deadline = std::time::Instant::now() + std::time::Duration::from_secs(60);
        while ![&canonical, &foreign].iter().all(|handle| {
            app.world()
                .resource::<AssetServer>()
                .is_loaded_with_dependencies(handle.id())
        }) {
            assert!(
                std::time::Instant::now() < deadline,
                "station GLBs must load"
            );
            app.update();
            std::thread::sleep(std::time::Duration::from_millis(5));
        }
        let gltfs = app.world().resource::<Assets<Gltf>>();
        let kit = gltfs.get(&canonical).unwrap();
        let server = app.world().resource::<AssetServer>();
        let standard = |handle: &Handle<bevy::gltf::GltfMaterial>| {
            let path = server.get_path(handle.id()).unwrap().clone_owned();
            let label = format!("{}/std", path.label().unwrap());
            server
                .get_handle::<StandardMaterial>(path.with_label(label))
                .unwrap()
        };
        let window = standard(&kit.named_materials[WINDOWS]);
        let (body_name, body) = kit
            .named_materials
            .iter()
            .find(|(name, _)| name.as_ref() != WINDOWS)
            .map(|(name, handle)| (name.to_string(), standard(handle)))
            .unwrap();
        let foreign_window = standard(&gltfs.get(&foreign).unwrap().named_materials[WINDOWS]);
        let originals: Vec<_> = [&window, &body, &foreign_window]
            .into_iter()
            .map(|handle| {
                app.world()
                    .resource::<Assets<StandardMaterial>>()
                    .get(handle)
                    .unwrap()
                    .clone()
            })
            .collect();
        // A foreign pack can use the same kit and material name. Neither
        // that alias, the solid body, nor an incorrectly named entity owns
        // the canonical window correction.
        app.world_mut().spawn((
            GltfMaterialName(WINDOWS.into()),
            MeshMaterial3d(foreign_window.clone()),
        ));
        app.world_mut()
            .spawn((GltfMaterialName(body_name), MeshMaterial3d(body.clone())));
        app.world_mut().spawn((
            GltfMaterialName("other_window".into()),
            MeshMaterial3d(window.clone()),
        ));
        app.update();
        for (handle, original) in [&window, &body, &foreign_window]
            .into_iter()
            .zip(&originals)
        {
            assert_eq!(
                format!(
                    "{:?}",
                    app.world()
                        .resource::<Assets<StandardMaterial>>()
                        .get(handle)
                        .unwrap()
                ),
                format!("{original:?}")
            );
        }
        app.world_mut().spawn((
            GltfMaterialName(WINDOWS.into()),
            MeshMaterial3d(window.clone()),
        ));
        app.update();
        let materials = app.world().resource::<Assets<StandardMaterial>>();
        let mut expected_window = originals[0].clone();
        expected_window.depth_bias = 1.0;
        assert_eq!(
            format!("{:?}", materials.get(&window).unwrap()),
            format!("{expected_window:?}")
        );
        for (handle, original) in [&body, &foreign_window].into_iter().zip(&originals[1..]) {
            assert_eq!(
                format!("{:?}", materials.get(handle).unwrap()),
                format!("{original:?}")
            );
        }
        // Process glow and power still use the authored emissive, rather
        // than treating the depth preparation as a new lighting base.
        app.insert_resource(ReplayRes(
            crate::replay::Replay::from_json(crate::replay::SAMPLE_REPLAY).unwrap(),
        ))
        .insert_resource(WindowMaterial {
            handle: Some(window.clone()),
            ..default()
        })
        .insert_resource(WindowBoost(2.0, 0.0, 1.0, 0.0))
        .add_systems(Update, boost_windows.after(prepare_window_depth));
        app.update();
        Panes::of(&originals[0])
            .lit(&WindowBoost(2.0, 0.0, 1.0, 0.0))
            .write(&mut expected_window);
        assert_eq!(
            format!(
                "{:?}",
                app.world()
                    .resource::<Assets<StandardMaterial>>()
                    .get(&window)
                    .unwrap()
            ),
            format!("{expected_window:?}")
        );
        app.world_mut()
            .resource_mut::<Messages<AssetEvent<StandardMaterial>>>()
            .clear();
        app.update();
        assert!(
            !app.world_mut()
                .resource_mut::<Messages<AssetEvent<StandardMaterial>>>()
                .drain()
                .any(|event| matches!(event, AssetEvent::Modified { id } if id == window.id())),
            "settled window preparation must not keep invalidating the material pipeline"
        );
    }
}

#[cfg(test)]
mod power_tests {
    use super::*;
    use crate::replay::{Frame, Replay};

    /// The panes are painted amber, so they looked lit in a blackout.
    #[test]
    fn a_blackout_blackens_the_panes_and_power_brings_them_back() {
        let mut app = App::new();
        app.init_resource::<Assets<StandardMaterial>>()
            .init_resource::<WindowBoost>()
            .init_resource::<WindowMaterial>()
            .insert_resource(ReplayRes(Replay::default()))
            .add_systems(Update, boost_windows);
        let authored = StandardMaterial {
            base_color: LinearRgba::rgb(1.0, 0.58, 0.16).into(),
            emissive: LinearRgba::rgb(2.68, 1.55, 0.51),
            ..default()
        };
        let lit = Panes::of(&authored);
        let handle = app
            .world_mut()
            .resource_mut::<Assets<StandardMaterial>>()
            .add(authored);
        app.world_mut().spawn((
            GltfMaterialName(WINDOWS.into()),
            MeshMaterial3d(handle.clone()),
        ));
        let mut shown = |pulse: f32, hit: f32, heat: f32, power: f32| {
            app.insert_resource(WindowBoost(pulse, hit, heat, power));
            app.update();
            Panes::of(
                app.world()
                    .resource::<Assets<StandardMaterial>>()
                    .get(&handle)
                    .unwrap(),
            )
        };
        assert_eq!(shown(1.0, 0.0, 1.0, 1.0), lit);
        let dark = shown(1.0, 0.0, 1.0, 0.0);
        assert!(dark.paint.to_vec3().max_element() < 0.01, "{dark:?}");
        assert!(dark.glow.red > 0.05 && dark.glow.red < 0.3, "{dark:?}");
        assert!(dark.glow.green < dark.glow.red * 0.1, "red, {dark:?}");
        // Work, a hit or the cold does not change the emergency light.
        assert_eq!(shown(3.0, 1.0, COLD_GAIN, 0.0), dark);
        // Relit as it fails, no window is brighter than an ordinary lit one.
        let failing = shown(3.0, 0.0, 1.0, 0.95).glow.to_vec3();
        assert!(failing.cmple(lit.glow.to_vec3()).all(), "{failing}");
        assert_eq!(shown(1.0, 0.0, 1.0, 1.0), lit, "power is back");
        // A cold station with power is dim, and still amber.
        let cold = shown(1.0, 0.0, COLD_GAIN, 1.0);
        assert_eq!(cold.paint, lit.paint);
        assert!(cold.glow.green > cold.glow.red * 0.5);
    }

    #[test]
    fn windows_go_dark_with_a_flicker_and_come_back() {
        let mut replay = Replay::default();
        for (tick, ok) in [
            (0u64, true),
            (120, true),
            (240, false),
            (600, false),
            (720, true),
        ] {
            replay.frames.push(Frame {
                tick,
                power_ok: Some(ok),
                ..default()
            });
        }
        let replay = ReplayRes(replay);
        assert_eq!(power_gain(&replay, 100.0), 1.0);
        // Dark at once, back up for the second step, then dark.
        assert_eq!(power_gain(&replay, 242.5), 0.0);
        assert_eq!(power_gain(&replay, 247.5), 0.95);
        assert_eq!(power_gain(&replay, 257.5), 0.0);
        assert_eq!(power_gain(&replay, 400.0), 0.0);
        assert_eq!(power_gain(&replay, 800.0), 1.0);
    }
}

#[cfg(test)]
mod puff_tests {
    use super::*;

    #[test]
    fn scientists_processing_on_one_tick_share_a_puff_and_newer_retires_older() {
        let p = puffs(&[(1109, 1), (1077, 1), (1109, 0), (1075, 0)]);
        assert_eq!(
            p,
            vec![
                (1109, 0, None),
                (1077, 1, Some(1109)),
                (1075, 0, Some(1077)),
            ]
        );
    }

    #[test]
    fn a_retired_puff_fades_rather_than_pops() {
        let alpha = |fade: f32| {
            let mut buffer = FxBuffer::default();
            process_puff(&mut buffer, 7, 0.5, Vec3::ZERO, Vec3::Y, fade);
            buffer
                .particles
                .iter()
                .map(|p| p.color.alpha)
                .fold(0.0, f32::max)
        };
        assert!(alpha(0.5) > 0.0 && alpha(0.5) < alpha(1.0));
        assert_eq!(alpha(0.0), 0.0);
    }
}
