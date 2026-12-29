//! Separate observed feeding animals whose simulator positions coincide.
//! The offsets are presentation only, derived from restricted replay history.

use bevy::prelude::*;

use crate::replay::Replay;

const EASE_TICKS: f32 = 20.0;
// Co-located scientists spread along (1, 1). Put the feeding line across
// their path so they can walk between animals to reach the same node.
pub(super) const AXIS: Vec2 = Vec2::new(
    -std::f32::consts::FRAC_1_SQRT_2,
    std::f32::consts::FRAC_1_SQRT_2,
);
const AISLE: f32 = 4.0 * super::avoidance::SUIT_RADIUS;

/// The simulator piles a herd on the exact same feeding point. As another
/// joins, the previous members step half a body pitch down the feeding line.
/// Keep this displacement separate from the distance in the recorded path.
#[derive(Clone, Copy, Default, Debug, PartialEq)]
pub(super) struct FeedingStep {
    pub offset: f32,
    pub walk: f32,
}

impl FeedingStep {
    pub fn position(self, recorded: Vec2) -> Vec2 {
        recorded + AXIS * self.offset
    }

    pub fn facing() -> Vec2 {
        -AXIS
    }

    pub fn phase(self, cycle: f32, stride: f32) -> f32 {
        // A departure can also make a grazer take a short step backwards.
        (cycle - self.offset / stride.max(0.01)).rem_euclid(1.0)
    }

    pub fn blend(self, weights: [f32; 3]) -> [f32; 3] {
        let [idle, walk, feed] = weights;
        let rest = 1.0 - self.walk;
        [idle * rest, self.walk + walk * rest, feed * rest]
    }
}

/// Reconstruct transitions from past observed membership, including the
/// elapsed fraction of the current tick. Never sample a future membership
/// or a body hidden in this view. This also works after a backward seek.
pub(super) fn steps(
    replay: &Replay,
    tick: f32,
    visible: &[u32],
    radius: impl Fn(&str) -> f32,
) -> Vec<(u32, FeedingStep)> {
    let now = replay.fauna_at(tick);
    let mut group: Vec<_> = now
        .iter()
        .filter(|(f, _)| visible.contains(&f.id))
        .map(|(f, _)| {
            (
                *f,
                radius(&f.kind) * 2.2 + 2.0 + AISLE,
                None::<(f32, f32, usize)>,
                FeedingStep::default(),
            )
        })
        .collect();
    let first = replay.sample(tick).a;
    for frame in replay.frames[..=first].iter().rev() {
        let age = (tick - frame.tick as f32).max(0.0);
        let mut feeding: Vec<_> = frame
            .fauna
            .iter()
            .filter(|f| {
                matches!(f.state.as_str(), "feeding" | "foraging")
                    && (visible.contains(&f.id) || !now.iter().any(|(a, _)| a.id == f.id))
            })
            .collect();
        feeding.sort_unstable_by_key(|f| f.id);
        for (animal, spacing, newer, step) in &mut group {
            let id = animal.id;
            let rank = feeding.iter().find(|a| a.id == id).map(|a| {
                let mut rank = 0.0;
                let mut count = 1;
                for b in &feeding {
                    if a.kind == b.kind
                        && a.id != b.id
                        && Vec2::new(a.x - b.x, a.y - b.y).length_squared() < 4.0
                    {
                        rank += if a.id < b.id { -0.5 } else { 0.5 };
                        count += 1;
                    }
                }
                (rank, count)
            });
            let (position, count) = rank.unwrap_or_default();
            if let Some((next, since, size)) = *newer {
                // A herd seen for the first time is already spread out.
                // Only a birth among visible residents needs a step. Two
                // simultaneous arrivals must leave two half-pitches free.
                let from = if rank.is_none() && size > 1 {
                    let residents = feeding
                        .iter()
                        .filter(|a| {
                            a.kind == animal.kind
                                && Vec2::new(a.x - animal.x, a.y - animal.y).length_squared() < 4.0
                        })
                        .count();
                    if residents == 0 {
                        next
                    } else {
                        next + next.signum() * size.saturating_sub(residents) as f32 * 0.5
                    }
                } else {
                    position
                };
                let delta: f32 = (from - next) * *spacing;
                if delta.abs() > 0.001 {
                    let t = (since / EASE_TICKS).clamp(0.0, 1.0);
                    let ease = t * t * (3.0 - 2.0 * t);
                    step.offset += delta * (1.0 - ease);
                    step.walk = step.walk.max((t.min(1.0 - t) * 10.0).min(1.0));
                }
            } else {
                step.offset = position * *spacing;
            }
            *newer = Some((position, age, count));
        }
        if age >= EASE_TICKS {
            break;
        }
    }
    group
        .into_iter()
        .map(|(animal, _, _, step)| (animal.id, step))
        .collect()
}

#[cfg(test)]
fn positions(
    replay: &Replay,
    tick: f32,
    visible: &[u32],
    radius: impl Fn(&str) -> f32,
) -> Vec<(u32, Vec2)> {
    let poses = steps(replay, tick, visible, radius);
    replay
        .fauna_at(tick)
        .into_iter()
        .filter_map(|(f, p)| {
            poses
                .iter()
                .find(|(id, _)| *id == f.id)
                .map(|(_, step)| (f.id, step.position(p)))
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{FaunaFrame, Frame};

    const SPACING: f32 = 19.6 + super::AISLE;

    fn positions(replay: &Replay, tick: f32, visible: &[u32]) -> Vec<(u32, Vec2)> {
        super::positions(replay, tick, visible, |_| 8.0)
    }

    fn animal(id: u32) -> FaunaFrame {
        FaunaFrame {
            id,
            kind: "trellis_grazer".into(),
            state: "foraging".into(),
            x: 30.0,
            y: -12.0,
            ..default()
        }
    }

    fn replay() -> Replay {
        Replay {
            frames: vec![
                Frame {
                    tick: 0,
                    fauna: vec![animal(7)],
                    ..default()
                },
                Frame {
                    tick: 30,
                    fauna: vec![animal(9), animal(7)],
                    ..default()
                },
                Frame {
                    tick: 60,
                    fauna: vec![animal(9), animal(7)],
                    ..default()
                },
            ],
            ..default()
        }
    }

    #[test]
    fn a_newly_seen_group_is_already_spread_around_the_approach() {
        let mut r = replay();
        let ids = [7, 8, 9, 10];
        r.frames[0].fauna.clear();
        for frame in &mut r.frames[1..] {
            frame.fauna = ids.map(animal).to_vec();
        }
        let radius = 15.4;
        let shown = |at| super::positions(&r, at, &ids, |_| radius);
        assert_eq!(shown(30.0), shown(50.0));
        let station = Vec2::new(30.0, -12.0);
        let route = Vec2::new(0.23, 1.0);
        for (_, body) in shown(30.0) {
            for meters in -70..=0 {
                let feet = station - Vec2::X * 5.0 + route * meters as f32;
                assert!(body.distance(feet) > radius + super::super::avoidance::SUIT_RADIUS);
            }
        }
    }

    #[test]
    fn two_newborns_fit_beside_two_residents_at_every_phase() {
        let mut r = replay();
        r.frames[0].fauna.push(animal(8));
        for frame in &mut r.frames[1..] {
            frame.fauna = [7, 8, 9, 10].map(animal).to_vec();
        }
        for tick in [30., 31., 35., 40., 49., 50.] {
            let line = positions(&r, tick, &[7, 8, 9, 10]);
            for pair in line.windows(2) {
                assert!((pair[0].1.distance(pair[1].1) - SPACING).abs() < 1e-4);
            }
        }
    }

    #[test]
    fn births_ease_apart_and_seeking_reconstructs_the_same_positions() {
        let r = replay();
        let point = Vec2::new(30.0, -12.0);
        let at_birth = positions(&r, 30.0, &[7, 9]);
        let later = positions(&r, 50.0, &[7, 9]);
        let resident = at_birth.iter().find(|(id, _)| *id == 7).unwrap();
        assert!(resident.1.distance(point) < 1.0);
        assert!((later[0].1.distance(later[1].1) - SPACING).abs() < 1e-3);
        assert!((positions(&r, 30.1, &[7, 9])[0].1 - at_birth[0].1).length() < 1.0);
        let _ = positions(&r, 60.0, &[7, 9]);
        assert_eq!(positions(&r, 50.0, &[7, 9]), later);
        assert_eq!(r.frames[1].fauna[0].x, 30.0);
    }

    #[test]
    fn feeding_hooves_counter_the_displayed_travel_at_fractional_ticks() {
        let r = replay();
        let sample = |t| steps(&r, t, &[7, 9], |_| 8.0);
        let stride = 6.912;
        for i in 0..2 {
            let a = sample(37.75)[i].1;
            let b = sample(38.0)[i].1;
            let travel =
                (b.position(Vec2::ZERO) - a.position(Vec2::ZERO)).dot(FeedingStep::facing());
            assert!(travel > 0.1);
            let swing = (b.phase(0.3, stride) - a.phase(0.3, stride)).rem_euclid(1.0) * stride;
            assert!((travel - swing).abs() < 1e-5);
            assert_eq!(b.blend([0., 0., 1.]), [0., 1., 0.]);
            assert_eq!(sample(51.0)[i].1.walk, 0.0);
            assert_eq!(sample(37.75)[i].1, a);
        }
        for time in [30., 30.1, 33., 39., 48., 50.] {
            let pair = positions(&r, time, &[7, 9]);
            assert!((pair[0].1.distance(pair[1].1) - SPACING).abs() < 1e-4);
        }
    }

    #[test]
    fn larger_models_need_larger_gaps_without_changing_the_observed_center() {
        let r = replay();
        let small = super::positions(&r, 60.0, &[7, 9], |_| 8.0);
        let large = super::positions(&r, 60.0, &[7, 9], |_| 20.0);
        assert!(large[0].1.distance(large[1].1) > 2.0 * 20.0);
        assert!(large[0].1.distance(large[1].1) > small[0].1.distance(small[1].1));
        assert!(((large[0].1 + large[1].1) * 0.5 - Vec2::new(30.0, -12.0)).length() < 1e-4);
    }

    #[test]
    fn hidden_and_other_species_do_not_move_the_visible_animal() {
        let mut r = replay();
        assert_eq!(positions(&r, 60.0, &[7]), vec![(7, Vec2::new(30.0, -12.0))]);
        r.frames[1].fauna[0].kind = "ore_mite".into();
        r.frames[2].fauna[0].kind = "ore_mite".into();
        for (_, p) in positions(&r, 60.0, &[7, 9]) {
            assert_eq!(p, Vec2::new(30.0, -12.0));
        }
        assert!(positions(&r, 60.0, &[]).is_empty());
    }

    #[test]
    fn observed_departures_ease_the_remaining_body_without_drawing_the_lost_one() {
        let mut r = replay();
        r.frames.push(Frame {
            tick: 90,
            fauna: vec![animal(7)],
            ..default()
        });
        r.frames.push(Frame {
            tick: 120,
            fauna: vec![animal(7)],
            ..default()
        });
        let before = positions(&r, 89.9, &[7, 9]);
        let left = positions(&r, 90.0, &[7]);
        assert_eq!(left.len(), 1);
        assert!(
            left[0]
                .1
                .distance(before.iter().find(|(id, _)| *id == 7).unwrap().1)
                < 1.0
        );
        let halfway = positions(&r, 100.0, &[7]);
        let point = Vec2::new(30.0, -12.0);
        assert!(halfway[0].1.distance(point) < left[0].1.distance(point));
        assert!(positions(&r, 110.0, &[7])[0].1.distance(point) < 1e-3);
        let mut different_future = r.clone();
        different_future
            .frames
            .last_mut()
            .unwrap()
            .fauna
            .push(animal(20));
        assert_eq!(positions(&different_future, 100.0, &[7]), halfway);
        assert_eq!(positions(&r, 100.0, &[7]), halfway);
    }

    #[test]
    fn travelling_and_separate_feeding_animals_keep_recorded_positions() {
        let mut r = replay();
        for frame in &mut r.frames {
            for f in &mut frame.fauna {
                f.state = "travelling".into();
            }
        }
        for (_, p) in positions(&r, 60.0, &[7, 9]) {
            assert_eq!(p, Vec2::new(30.0, -12.0));
        }
        for frame in &mut r.frames {
            for f in &mut frame.fauna {
                f.state = "feeding".into();
                f.x += f.id as f32 * 10.0;
            }
        }
        for (id, p) in positions(&r, 60.0, &[7, 9]) {
            assert_eq!(p.x, 30.0 + id as f32 * 10.0);
        }
    }
}
