//! Scientists in the art theme (art_design.md section 1.7): a suited
//! figure drawn from the atlas under each marker. The classic marker keeps
//! its halo (the identity ring at the feet) and its progress bar; its ring,
//! dark disc and icon hide.
//!
//! Layers, back to front: a shadow, the pack (one outline per scientist,
//! in the suit's darker shade), the suit (white art tinted with the
//! scientist's color), the helmet (never tinted), carried-item pips in a row
//! at the feet in the lane colors (squares raw, diamonds processed), an action
//! icon beside the helmet, a `zZ` while exhausted, and an antenna blink in
//! the scientist's color for a moment after it sends a message.
//!
//! Frames come from the tick (section 4): `(tick / ticks_per_frame +
//! phase) % frames`, with the phase from the scientist's index (review
//! R10), and hold on the key pose above 480 ticks a second. A screenshot
//! at a tick is the same every run.

use bevy::prelude::*;

use crate::agents::{AgentMarker, MarkerPart};
use crate::overlay_fog::FogView;
use crate::palette;
use crate::playback::{PULSE_MAX_SPEED, Playback};
use crate::replay::{AgentFrame, ReplayRes};
use crate::view::ScreenScaled;

use super::registry::Registry;

/// Sources are drawn at 2x: 48 px art is a 24 px figure.
const SCALE: f32 = 0.5;
/// The whole figure's scale, so a scientist reads beside the 62 px props
/// and the 112 px station at full-map zoom: 36 px, still below the
/// sources' 48 px.
const FIGURE: f32 = 1.5;
/// Where the halo lies: under the figure's feet.
const HALO_Y: f32 = -6.0;
/// Carried pips shown at most.
const MAX_PIPS: usize = 5;
/// Ticks the antenna blinks after a send.
const BLINK_TICKS: u64 = 20;

/// A scientist's figure: the parent of its parts, flipped to face travel.
#[derive(Component)]
pub struct Suit(pub usize);

/// One part of a scientist's figure.
#[derive(Component, Clone, Copy, PartialEq, Eq, Debug)]
pub enum SuitPart {
    Body,
    Helmet,
    Pack,
    Pip(usize),
    Action,
    Sleep,
    Antenna,
    /// A red `!` over the helmet while a fauna hunts this scientist
    /// (`apparent_target`, p3_design.md section 12).
    Hunted,
}

/// A part's owner.
#[derive(Component)]
pub struct Owner(pub usize);

/// The pose and frame of a scientist doing `action`, or exhausted.
pub fn pose(action: &str, exhausted: bool) -> (&'static str, u64, u64) {
    // (pose, frames, ticks per frame)
    if exhausted {
        return ("exhausted", 1, 1);
    }
    match verb(action) {
        "move" => ("walk", 4, 8),
        "gather" => ("work", 2, 10),
        "process" | "deposit" | "build" | "repair" => ("work", 2, 15),
        "repel" => ("repel", 1, 1),
        _ => ("idle", 2, 30),
    }
}

/// The action's verb: "move", "gather", "process", ... ("move_to" is move).
pub fn verb(action: &str) -> &str {
    let a = action.split([' ', ':', '(']).next().unwrap_or("");
    match a {
        a if a.starts_with("move") => "move",
        a if a.starts_with("gather") => "gather",
        a if a.starts_with("process") => "process",
        a if a.starts_with("deposit") => "deposit",
        a if a.starts_with("repel") => "repel",
        a if a.starts_with("build") => "build",
        a if a.starts_with("repair") => "repair",
        _ => "",
    }
}

/// The frame index at `tick` (section 4), held at 0 when `still`.
pub fn frame_at(tick: u64, frames: u64, ticks_per_frame: u64, phase: u64, still: bool) -> u64 {
    if still || frames <= 1 {
        return 0;
    }
    (tick / ticks_per_frame.max(1) + phase) % frames
}

/// Carried items as pips: (lane, processed), one per unit, at most
/// `MAX_PIPS`. "cryo_crystal x2" is two raw power pips.
pub fn carried_pips(carrying: &[String]) -> Vec<(&'static str, bool)> {
    let mut out = Vec::new();
    for item in carrying {
        let mut parts = item.split(" x");
        let kind = parts.next().unwrap_or("");
        let count: usize = parts
            .next()
            .and_then(|n| n.trim().parse().ok())
            .unwrap_or(1);
        let (lane, goods) = match kind {
            "geothermal_ore" => ("thermal", false),
            "heat_cell" => ("thermal", true),
            "cryo_crystal" => ("power", false),
            "fuel_rod" => ("power", true),
            "xenoflora_sample" => ("biofilter", false),
            "filter_compound" => ("biofilter", true),
            _ => continue,
        };
        for _ in 0..count {
            if out.len() < MAX_PIPS {
                out.push((lane, goods));
            }
        }
    }
    out
}

fn desaturate(c: Color, amount: f32) -> Color {
    let s = c.to_srgba();
    let grey = 0.2126 * s.red + 0.7152 * s.green + 0.0722 * s.blue;
    Color::srgb(
        s.red + (grey - s.red) * amount,
        s.green + (grey - s.green) * amount,
        s.blue + (grey - s.blue) * amount,
    )
}

/// Hide the classic marker's ring, disc and icon, and dress each scientist.
pub fn dress_agents(
    mut commands: Commands,
    registry: Res<Registry>,
    markers: Query<(Entity, &AgentMarker)>,
    mut parts: Query<(&MarkerPart, &mut Visibility, &mut Transform)>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<ColorMaterial>>,
) {
    let Some(_) = registry.sprite("actor/scientist/idle/0", SCALE, Color::WHITE) else {
        // No scientist art: keep the classic marker.
        return;
    };
    for (part, mut v, mut t) in &mut parts {
        if matches!(part, MarkerPart::Ring | MarkerPart::Disc | MarkerPart::Icon) {
            *v = Visibility::Hidden;
        }
        if *part == MarkerPart::Halo {
            if palette::isometric() {
                // The mesh actor owns a world-space ground ring. The 2D
                // projected halo can drift away from its feet in the
                // isometric camera, especially on uneven terrain.
                *v = Visibility::Hidden;
            } else {
                t.translation.y = HALO_Y;
                t.scale = Vec3::new(13.0, 5.0, 1.0);
            }
        }
    }
    if palette::isometric() {
        return;
    }
    let disc = meshes.add(Circle::new(1.0));
    let shadow = materials.add(Color::srgba(0.0, 0.0, 0.0, 0.45));
    for (entity, marker) in &markers {
        let i = marker.0;
        let suit = palette::agent_color(i);
        let sprite = |key: &str, color: Color| registry.sprite(key, SCALE, color);
        commands.entity(entity).with_children(|p| {
            p.spawn((
                Suit(i),
                Transform::from_xyz(0.0, 7.0, 0.4).with_scale(Vec3::splat(FIGURE)),
                Visibility::default(),
            ))
            .with_children(|s| {
                s.spawn((
                    Mesh2d(disc.clone()),
                    MeshMaterial2d(shadow.clone()),
                    Transform::from_xyz(0.0, -8.5, -0.3).with_scale(Vec3::new(8.0, 2.6, 1.0)),
                ));
                let mut part = |key: &str, color: Color, kind: SuitPart, t: Transform| {
                    if let Some(sp) = sprite(key, color) {
                        s.spawn((Owner(i), kind, sp, t));
                    }
                };
                part(
                    &format!("actor/pack/{}", i % 8),
                    suit.darker(0.22),
                    SuitPart::Pack,
                    Transform::from_xyz(0.0, 0.0, -0.1),
                );
                part(
                    "actor/scientist/idle/0",
                    suit,
                    SuitPart::Body,
                    Transform::from_xyz(0.0, 0.0, 0.0),
                );
                part(
                    "actor/helmet",
                    Color::WHITE,
                    SuitPart::Helmet,
                    Transform::from_xyz(0.0, 0.0, 0.1),
                );
                for slot in 0..MAX_PIPS {
                    if let Some(mut sp) = sprite("actor/pip/raw", Color::WHITE) {
                        sp.custom_size = Some(Vec2::splat(4.0));
                        s.spawn((
                            Owner(i),
                            SuitPart::Pip(slot),
                            sp,
                            // A row at the feet, so the pack outline that tells
                            // scientists apart in grayscale stays clear (R4).
                            // The panel keeps the exact counts.
                            Transform::from_xyz(-7.0 + slot as f32 * 3.6, -11.0, 0.2),
                            Visibility::Hidden,
                        ));
                    }
                }
                if let Some(mut sp) = sprite("icon/move", palette::TEXT) {
                    sp.custom_size = Some(Vec2::splat(9.0));
                    s.spawn((
                        Owner(i),
                        SuitPart::Action,
                        sp,
                        Transform::from_xyz(11.0, 8.0, 0.3),
                        Visibility::Hidden,
                    ));
                }
                if let Some(mut sp) = sprite("icon/sleep", palette::TEXT_MUTED) {
                    sp.custom_size = Some(Vec2::splat(9.0));
                    s.spawn((
                        Owner(i),
                        SuitPart::Sleep,
                        sp,
                        Transform::from_xyz(8.0, 9.0, 0.3),
                        Visibility::Hidden,
                    ));
                }
                if let Some(mut sp) = sprite("icon/alert", palette::fauna_color("stalker")) {
                    sp.custom_size = Some(Vec2::splat(10.0));
                    s.spawn((
                        Owner(i),
                        SuitPart::Hunted,
                        sp,
                        Transform::from_xyz(-11.0, 14.0, 0.35),
                        Visibility::Hidden,
                    ));
                }
                s.spawn((
                    Owner(i),
                    SuitPart::Antenna,
                    Mesh2d(disc.clone()),
                    MeshMaterial2d(materials.add(suit)),
                    Transform::from_xyz(-1.0, 12.5, 0.25).with_scale(Vec3::splat(1.8)),
                    Visibility::Hidden,
                ));
            });
        });
    }
}

fn set_vis(vis: &mut Visibility, on: bool) {
    let target = if on {
        Visibility::Inherited
    } else {
        Visibility::Hidden
    };
    if *vis != target {
        *vis = target;
    }
}

fn set_index(sprite: &mut Sprite, index: Option<usize>) {
    if let (Some(index), Some(atlas)) = (index, sprite.texture_atlas.as_mut())
        && atlas.index != index
    {
        atlas.index = index;
    }
}

/// Pose, frame, facing, carried pips, action icon, exhaustion and the
/// antenna blink, all from the frame at the playhead.
#[allow(clippy::type_complexity)]
pub fn update_suits(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    registry: Res<Registry>,
    mut suits: Query<(&Suit, &mut Transform), Without<ScreenScaled>>,
    fog: Res<FogView>,
    mut parts: Query<(&Owner, &SuitPart, &mut Visibility, Option<&mut Sprite>)>,
) {
    let Some(frame) = replay.try_frame(pb.tick) else {
        return;
    };
    let tick = pb.tick.max(0.0) as u64;
    let still = pb.playing && pb.speed() > PULSE_MAX_SPEED;
    for (suit, mut t) in &mut suits {
        let now = replay.agent_position(suit.0, pb.tick);
        let before = replay.agent_position(suit.0, (pb.tick - 6.0).max(0.0));
        if let (Some(a), Some(b)) = (before, now) {
            let dx = b.x - a.x;
            if dx.abs() > 0.05 {
                t.scale.x = if dx < 0.0 { -FIGURE } else { FIGURE };
            }
        }
    }
    let empty = AgentFrame::default();
    // Scientists some fauna in view is hunting or striking.
    let hunted: Vec<u32> = frame
        .fauna
        .iter()
        .filter(|f| matches!(f.state.as_str(), "hunting" | "attacking"))
        .filter(|f| !fog.fauna_hidden(f.id))
        .filter_map(|f| f.target)
        .collect();
    for (owner, part, mut vis, sprite) in &mut parts {
        let agent = frame.agents.get(owner.0).unwrap_or(&empty);
        let action = agent.display_action(tick);
        let exhausted = agent.exhausted;
        let suit = palette::agent_color(owner.0);
        // Fog hook: a teammate out of the focused scientist's view dims,
        // as its classic marker does.
        let a = fog.agent_alpha(owner.0);
        match (part, sprite) {
            (SuitPart::Body, Some(mut sp)) => {
                let (pose, frames, tpf) = pose(action, exhausted);
                let f = frame_at(tick, frames, tpf, owner.0 as u64, still);
                set_index(
                    &mut sp,
                    registry.index(&format!("actor/scientist/{pose}/{f}")),
                );
                let c = if exhausted {
                    desaturate(suit, 0.4)
                } else {
                    suit
                };
                let c = c.with_alpha(a);
                if sp.color != c {
                    sp.color = c;
                }
            }
            (SuitPart::Helmet, Some(mut sp)) => {
                let key = if exhausted {
                    "actor/helmet_low"
                } else {
                    "actor/helmet"
                };
                set_index(&mut sp, registry.index(key));
            }
            (SuitPart::Pip(slot), Some(mut sp)) => {
                let pips = carried_pips(&agent.carrying);
                let pip = pips.get(*slot);
                set_vis(&mut vis, pip.is_some());
                if let Some((lane, goods)) = pip {
                    let key = if *goods {
                        "actor/pip/goods"
                    } else {
                        "actor/pip/raw"
                    };
                    set_index(&mut sp, registry.index(key));
                    let c = palette::lane_color(lane).with_alpha(a);
                    if sp.color != c {
                        sp.color = c;
                    }
                }
            }
            (SuitPart::Action, Some(mut sp)) => {
                let v = verb(action);
                let key = format!("icon/{v}");
                let on = !v.is_empty() && !exhausted && registry.has(&key);
                set_vis(&mut vis, on);
                if on {
                    set_index(&mut sp, registry.index(&key));
                }
            }
            (SuitPart::Sleep, _) => set_vis(&mut vis, exhausted),
            (SuitPart::Hunted, _) => set_vis(&mut vis, hunted.contains(&(owner.0 as u32))),
            (SuitPart::Antenna, _) => {
                let sent = agent
                    .msg
                    .as_ref()
                    .is_some_and(|m| m.tick <= tick && tick - m.tick < BLINK_TICKS);
                set_vis(&mut vis, sent);
            }
            _ => {}
        }
    }
    // The fixed-color parts take the fog alpha too.
    for (owner, part, _, sprite) in &mut parts {
        if let (
            SuitPart::Pack | SuitPart::Helmet | SuitPart::Action | SuitPart::Sleep,
            Some(mut sp),
        ) = (part, sprite)
        {
            let c = sp.color.with_alpha(fog.agent_alpha(owner.0));
            if sp.color != c {
                sp.color = c;
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn poses_follow_the_action() {
        assert_eq!(pose("move", false).0, "walk");
        assert_eq!(pose("gather", false).0, "work");
        assert_eq!(pose("noop", false).0, "idle");
        assert_eq!(pose("move", true).0, "exhausted");
    }

    #[test]
    fn frames_come_from_the_tick_and_the_index_and_hold_when_fast() {
        assert_eq!(frame_at(0, 4, 8, 0, false), 0);
        assert_eq!(frame_at(8, 4, 8, 0, false), 1);
        assert_eq!(frame_at(8, 4, 8, 1, false), 2);
        assert_eq!(frame_at(40, 4, 8, 0, false), 1);
        assert_eq!(frame_at(40, 4, 8, 3, true), 0);
    }

    #[test]
    fn carried_items_become_pips_one_per_unit() {
        let c = vec!["cryo_crystal x2".to_string(), "heat_cell".to_string()];
        assert_eq!(
            carried_pips(&c),
            vec![("power", false), ("power", false), ("thermal", true)]
        );
        let many = vec!["xenoflora_sample x20".to_string()];
        assert_eq!(carried_pips(&many).len(), MAX_PIPS);
    }
}
