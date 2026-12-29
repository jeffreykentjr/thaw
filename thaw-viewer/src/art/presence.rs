//! When each scientist is on screen, and how solidly.
//!
//! A seat is told only which place a teammate is at. Its recording puts the
//! teammate at that place's center, moves it to the next one in a single
//! frame, and drops it when its place is unknown. Drawn as told, the suit
//! pops in and out. This module fades it: in where it appears, out at the
//! spot it was last seen, and out then in when it moves in one frame. The
//! suit is only ever drawn at a spot this view was told, and never between
//! two of them. Everything here is a function of the frames up to the tick.

use std::any::Any;
use std::borrow::Cow;

use bevy::camera::visibility::VisibilityRange;
use bevy::light::NotShadowCaster;
use bevy::prelude::*;

use super::iso_world::{IsoAgent, IsoFauna};
use crate::replay::{ChangeList, DerivedTable, EpisodeInfo, Frame, MapData, Replay, ReplayRes};

/// World seconds a suit takes to fade in, and to fade out.
const FADE_SECONDS: f32 = 0.25;

/// A tick at which a scientist appeared, disappeared or moved in one frame,
/// and whether its place is known from there on.
#[derive(Clone, Copy, Debug, PartialEq)]
struct Cut {
    tick: u64,
    known: bool,
}

#[derive(Clone, Copy, PartialEq)]
struct Place {
    at: Option<Vec2>,
    held: bool,
}

#[derive(Clone, Default)]
struct History {
    places: ChangeList<Place>,
    cuts: Vec<Cut>,
}

impl History {
    fn push(&mut self, frame: &Frame, agent: usize) {
        let state = frame.agents.get(agent);
        let place = Place {
            at: state.and_then(|a| Some(Vec2::new(a.x?, a.y?))),
            held: state.is_some_and(|a| a.snap),
        };
        // A held place lasts until the next frame, so any change from it is
        // a jump. Otherwise the scientist moves from one frame to the next.
        let cut = self.places.last().is_none_or(|before| {
            before.at.is_some() != place.at.is_some() || (before.held && before.at != place.at)
        });
        if cut {
            self.cuts.push(Cut {
                tick: frame.tick,
                known: place.at.is_some(),
            });
        }
        self.places.set(frame.tick, place);
    }
}

/// Every scientist's cuts, kept as the frames arrive.
#[derive(Clone, Default)]
pub(crate) struct Cuts(Vec<History>);

impl DerivedTable for Cuts {
    fn push(&mut self, episode: &EpisodeInfo, _map: &MapData, frame: &Frame) {
        let count = self.0.len().max(episode.agent_count);
        self.0
            .resize_with(count.max(frame.agents.len()), History::default);
        for (agent, history) in self.0.iter_mut().enumerate() {
            history.push(frame, agent);
        }
    }

    fn truncate_from(&mut self, tick: u64) {
        for history in &mut self.0 {
            history.places.truncate_from(tick);
            history.cuts.retain(|cut| cut.tick < tick);
        }
    }

    fn clear(&mut self) {
        self.0.clear();
    }

    fn clone_box(&self) -> Box<dyn DerivedTable> {
        Box::new(self.clone())
    }

    fn as_any(&self) -> &dyn Any {
        self
    }
}

pub(super) fn register(mut replay: ResMut<ReplayRes>) {
    replay.register::<Cuts>();
}

/// Scientist `agent`'s cuts, oldest first. Without the table (a model no
/// app has set up) they are worked out from the frames.
fn cuts(replay: &Replay, agent: usize) -> Cow<'_, [Cut]> {
    if let Some(table) = replay.table::<Cuts>() {
        return Cow::Borrowed(table.0.get(agent).map_or(&[], |h| h.cuts.as_slice()));
    }
    let mut history = History::default();
    for frame in &replay.frames {
        history.push(frame, agent);
    }
    Cow::Owned(history.cuts)
}

/// The tick scientist `agent` has been drawn without a jump since, at `tick`.
pub(crate) fn since(replay: &Replay, agent: usize, tick: f32) -> f32 {
    let cuts = cuts(replay, agent);
    let i = cuts.partition_point(|cut| cut.tick as f32 <= tick);
    i.checked_sub(1)
        .map_or(replay.first_tick(), |i| cuts[i].tick as f32)
}

/// How a suit is drawn: posed as at `tick`, `solid` from 0 to 1.
#[derive(Clone, Copy, Debug, PartialEq)]
pub(crate) struct Shown {
    pub tick: f32,
    pub solid: f32,
}

/// How scientist `agent`'s suit is drawn at `tick`, or None when it is not.
/// After a jump or a disappearance it first fades out at the last spot, as
/// it stood there.
pub(crate) fn shown(replay: &Replay, agent: usize, tick: f32) -> Option<Shown> {
    let cuts = cuts(replay, agent);
    let end = cuts.partition_point(|cut| cut.tick as f32 <= tick);
    let last = end.checked_sub(1)?;
    let fade = FADE_SECONDS * crate::fx::tick_rate(&replay.episode);
    // Go back to a cut that came after any earlier fade was over.
    let mut from = last;
    while from > 0 && cuts[from].tick - cuts[from - 1].tick < (2.0 * fade).ceil() as u64 {
        from -= 1;
    }
    // The last moment before the cut that ended stretch `i`.
    let leaving = |i: usize| cuts[i + 1].tick as f32 - 0.01;
    // The recording's first frame is no appearance.
    let mut drawn = from.saturating_sub(1);
    let mut solid = f32::from(u8::from(cuts[drawn].known));
    for now in from..=last {
        let until = if now == last {
            tick
        } else {
            cuts[now + 1].tick as f32
        };
        let mut left = until - cuts[now].tick as f32;
        if drawn != now {
            let same = cuts[now].known
                && solid > 0.0
                && replay.agent_position(agent, leaving(drawn))
                    == replay.agent_position(agent, cuts[now].tick as f32);
            if !same {
                let spent = left.min(solid * fade);
                solid -= spent / fade;
                left -= spent;
            }
            if same || solid <= 1e-4 {
                drawn = now;
            }
        }
        if drawn == now && cuts[now].known {
            solid = (solid + left / fade).min(1.0);
        }
    }
    (solid > 1e-4).then(|| Shown {
        tick: if drawn == last { tick } else { leaving(drawn) },
        solid,
    })
}

/// How solidly animal `id` is drawn at `tick`. A player's view lists an
/// animal from the moment its place comes into sight, so it fades in over
/// the same moment as a suit. It counts back only through frames already
/// seen, and one lost for an instant does not blink.
pub(crate) fn animal(replay: &Replay, id: u32, tick: f32) -> f32 {
    let fade = FADE_SECONDS * crate::fx::tick_rate(&replay.episode);
    let end = replay.frames.partition_point(|f| f.tick as f32 <= tick);
    let from = tick - 2.0 * fade;
    let start = replay.frames[..end]
        .partition_point(|f| f.tick as f32 <= from)
        .saturating_sub(1);
    let listed = |f: &Frame| f.fauna.iter().any(|a| a.id == id);
    let frames = &replay.frames[start..end];
    let mut solid = frames
        .first()
        .map_or(0.0, |f| f32::from(u8::from(listed(f))));
    for (i, frame) in frames.iter().enumerate() {
        let until = frames.get(i + 1).map_or(tick, |f| f.tick as f32);
        let change = (until - (frame.tick as f32).max(from)).max(0.0) / fade;
        solid = (solid + if listed(frame) { change } else { -change }).clamp(0.0, 1.0);
    }
    solid
}

/// How solidly a suit or an animal is drawn, 0 to 1. On each `IsoAgent` and
/// `IsoFauna`.
#[derive(Component, Clone, Copy, PartialEq)]
pub(crate) struct Solid(pub f32);

impl Default for Solid {
    fn default() -> Self {
        Solid(1.0)
    }
}

/// Bevy thins a mesh out in this many steps.
const LEVELS: f32 = 16.0;

/// Bevy's cross-fade between levels of detail thins a mesh out, in any
/// material, by its distance from the camera. A range this deep makes the
/// distance count for nothing, so where the range starts sets the fade.
const DEEP: f32 = 1.0e7;

fn range(solid: f32) -> VisibilityRange {
    let level = ((1.0 - solid) * LEVELS).round().clamp(0.0, LEVELS - 1.0);
    let start = -level / LEVELS * DEEP;
    VisibilityRange {
        start_margin: -DEEP..-DEEP,
        end_margin: start..start + DEEP,
        use_aabb: false,
    }
}

/// A part whose shadow this module took away until its body is there.
#[derive(Component)]
pub(super) struct Faint;

type Drawn = (
    Option<&'static VisibilityRange>,
    Has<Faint>,
    Has<NotShadowCaster>,
);
type Bodies = Or<(With<IsoAgent>, With<IsoFauna>)>;

/// Fade every mesh a suit or an animal is made of, cargo and rings
/// included. A solid one keeps a range too, so its first fade needs no new pipeline.
pub(super) fn fade_suits(
    mut commands: Commands,
    suits: Query<(Entity, &Solid), Bodies>,
    children: Query<&Children>,
    meshes: Query<Drawn, With<Mesh3d>>,
) {
    for (suit, solid) in &suits {
        let range = range(solid.0);
        // The shadow map can not thin a shadow out, so it comes and goes
        // halfway through the fade.
        let casts = solid.0 >= 0.5;
        for part in children.iter_descendants(suit) {
            let Ok((now, faint, dark)) = meshes.get(part) else {
                continue;
            };
            if now != Some(&range) {
                commands.entity(part).insert(range.clone());
            }
            if casts && faint {
                commands.entity(part).remove::<(Faint, NotShadowCaster)>();
            } else if !casts && !dark {
                commands.entity(part).insert((Faint, NotShadowCaster));
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::AgentFrame;

    /// A teammate known only by place: at one from the start, at another
    /// from tick 60, unknown from 120, back there from 180.
    fn told() -> Replay {
        let mut r = Replay::default();
        r.episode.tick_rate = Some(60.0);
        r.episode.agent_count = 1;
        r.register::<Cuts>();
        for tick in 0..=240 {
            let x = match tick {
                0..60 => Some(0.0),
                60..120 | 180.. => Some(100.0),
                _ => None,
            };
            r.push_frame(Frame {
                tick,
                agents: vec![AgentFrame {
                    x,
                    y: x.map(|_| 0.0),
                    snap: x.is_some(),
                    ..default()
                }],
                ..default()
            });
        }
        r
    }

    fn spot(r: &Replay, tick: f32) -> Option<(f32, f32)> {
        let shown = shown(r, 0, tick)?;
        Some((r.agent_position(0, shown.tick)?.x, shown.solid))
    }

    #[test]
    fn a_teammate_fades_at_each_jump_and_is_never_drawn_between_places() {
        let r = told();
        // Standing from the start: no fade in.
        assert_eq!(spot(&r, 0.0), Some((0.0, 1.0)));
        // Out at the first place, then in at the second.
        assert_eq!(spot(&r, 67.5), Some((0.0, 0.5)));
        assert_eq!(spot(&r, 82.5), Some((100.0, 0.5)));
        assert_eq!(spot(&r, 95.0), Some((100.0, 1.0)));
        // Out where it was last seen, then gone.
        assert_eq!(spot(&r, 127.5), Some((100.0, 0.5)));
        assert_eq!(spot(&r, 140.0), None);
        // In again.
        assert_eq!(spot(&r, 187.5), Some((100.0, 0.5)));
        let mut last = spot(&r, 0.0);
        for i in 1..=960 {
            let now = spot(&r, i as f32 * 0.25);
            let solid = |s: Option<(f32, f32)>| s.map_or(0.0, |s| s.1);
            assert!((solid(now) - solid(last)).abs() < 0.02, "at {i}");
            if let (Some(a), Some(b)) = (last, now) {
                assert!(a.0 == b.0 || a.1.max(b.1) < 0.02, "moved in view at {i}");
            }
            last = now;
        }
    }

    #[test]
    fn an_animal_coming_into_sight_fades_in() {
        let mut r = Replay::default();
        r.episode.tick_rate = Some(60.0);
        for tick in 0..=200 {
            let fauna = [(7, true), (9, tick >= 100 && tick != 160)]
                .into_iter()
                .filter(|(_, listed)| *listed)
                .map(|(id, _)| crate::replay::FaunaFrame { id, ..default() })
                .collect();
            r.push_frame(Frame {
                tick,
                fauna,
                ..default()
            });
        }
        assert_eq!(animal(&r, 7, 0.0), 1.0, "there from the start");
        assert_eq!(animal(&r, 9, 100.0), 0.0);
        assert!((animal(&r, 9, 107.5) - 0.5).abs() < 1e-3);
        assert_eq!(animal(&r, 9, 116.0), 1.0);
        let mut last = 0.0;
        for i in 0..400 {
            let t = 100.0 + i as f32 * 0.25;
            let now = animal(&r, 9, t);
            assert!((now - last).abs() < 0.02, "at {t}");
            assert!(t < 116.0 || now > 0.9, "blinks at {t}");
            last = now;
        }
    }

    /// An animal's shadow used to lie there before its body came.
    #[test]
    fn a_shadow_comes_with_its_body() {
        let mut app = App::new();
        app.add_systems(Update, fade_suits);
        let animal = app.world_mut().spawn(IsoFauna::for_test(0)).id();
        let part = |app: &mut App, own: bool| {
            let mut e = app.world_mut().spawn((Mesh3d::default(), ChildOf(animal)));
            if own {
                e.insert(NotShadowCaster);
            }
            e.id()
        };
        let (body, glass) = (part(&mut app, false), part(&mut app, true));
        for (solid, casts) in [
            (0.0, false),
            (0.4, false),
            (0.6, true),
            (1.0, true),
            (0.2, false),
        ] {
            app.world_mut().entity_mut(animal).insert(Solid(solid));
            app.update();
            let dark = |e: Entity| app.world().entity(e).contains::<NotShadowCaster>();
            assert_eq!(!dark(body), casts, "at {solid}");
            assert!(dark(glass), "a part that never casts stays so");
        }
    }

    #[test]
    fn a_teammate_lost_for_a_moment_does_not_blink() {
        let mut r = told();
        r.frames[30].agents[0].x = None;
        r.derived = default();
        assert!(spot(&r, 30.5).unwrap().1 > 0.95);
        for i in 0..100 {
            assert!(spot(&r, i as f32 * 0.5).unwrap().1 > 0.9);
        }
    }

    #[test]
    fn the_fade_reads_no_later_frame_and_survives_a_rewind() {
        let r = told();
        for cut in [59u64, 60, 70, 119, 125, 181] {
            let mut prefix = told();
            prefix.frames.truncate(cut as usize + 1);
            prefix.derived = default();
            assert_eq!(shown(&prefix, 0, cut as f32), shown(&r, 0, cut as f32));
        }
        let mut rewound = told();
        for frame in &r.frames[50..] {
            rewound.push_frame(frame.clone());
        }
        for i in 0..=240 {
            assert_eq!(shown(&rewound, 0, i as f32), shown(&r, 0, i as f32));
        }
    }

    #[test]
    fn a_walking_scientist_never_fades() {
        let mut r = Replay::default();
        r.episode.agent_count = 1;
        for tick in 0..100 {
            r.push_frame(Frame {
                tick,
                agents: vec![AgentFrame {
                    x: Some(tick as f32),
                    y: Some(0.0),
                    ..default()
                }],
                ..default()
            });
            assert_eq!(shown(&r, 0, tick as f32).unwrap().solid, 1.0);
        }
    }

    #[test]
    fn the_range_fades_by_level_at_any_distance() {
        // As `get_visibility_range_dither_level` in Bevy's mesh_functions.
        for (solid, level) in [(1.0, 0), (0.5, 8), (0.001, 15)] {
            let range = range(solid);
            for distance in [0.0f32, 40.0, 3000.0] {
                let end = &range.end_margin;
                assert!(distance >= end.start && range.is_visible_at_all(distance));
                let at = (distance - end.start) / (end.end - end.start) * 16.0;
                assert_eq!(at.round() as i32, level);
            }
        }
    }
}
