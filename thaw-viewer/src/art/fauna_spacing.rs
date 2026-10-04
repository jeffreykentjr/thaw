//! Separate observed feeding animals whose simulator positions coincide.
//! The offsets are presentation only, derived from restricted replay history.

use bevy::prelude::*;

use crate::replay::Replay;

const EASE_TICKS: f32 = 20.0;
const SAMPLES: usize = 40;

/// Return displayed positions without changing recorded animal coordinates.
/// Only currently visible bodies receive offsets. Previously observed members
/// that have left the current frame ease out of the group over the history
/// window. Current hidden members do not participate, even in past samples.
pub(super) fn positions(
    replay: &Replay,
    tick: f32,
    visible: &[u32],
    radius: impl Fn(&str) -> f32,
) -> Vec<(u32, Vec2)> {
    let at_tick = replay.fauna_at(tick);
    let current: Vec<_> = at_tick
        .iter()
        .copied()
        .filter(|(f, _)| visible.contains(&f.id))
        .collect();
    let mut offsets = vec![Vec2::ZERO; current.len()];
    let mut total = 0.0;
    for sample in 0..=SAMPLES {
        let back = sample as f32 * EASE_TICKS / SAMPLES as f32;
        if tick - back < 0.0 && sample > 0 {
            break;
        }
        let history: Vec<_> = replay
            .fauna_at((tick - back).max(0.0))
            .into_iter()
            .filter(|(f, _)| {
                matches!(f.state.as_str(), "feeding" | "foraging")
                    && (visible.contains(&f.id) || !at_tick.iter().any(|(now, _)| now.id == f.id))
            })
            .collect();
        let weight = (SAMPLES + 1 - sample) as f32;
        total += weight;
        for (index, (animal, _)) in current.iter().enumerate() {
            let Some((past, p)) = history.iter().find(|(f, _)| f.id == animal.id) else {
                continue;
            };
            let mut together: Vec<_> = history
                .iter()
                .filter(|(other, q)| other.kind == past.kind && q.distance(*p) < 2.0)
                .map(|(f, _)| f.id)
                .collect();
            together.sort_unstable();
            if together.len() < 2 {
                continue;
            }
            let rank = together.iter().position(|id| *id == animal.id).unwrap_or(0);
            // A fixed gap stacked larger creatures into one silhouette.
            // Use their public model envelope, with room for the idle sway.
            let spacing = radius(&past.kind) * 2.2 + 2.0;
            let spread = (rank as f32 - (together.len() - 1) as f32 * 0.5) * spacing;
            offsets[index] += Vec2::splat(std::f32::consts::FRAC_1_SQRT_2 * spread) * weight;
        }
    }
    current
        .into_iter()
        .zip(offsets)
        .map(|((f, p), offset)| (f.id, p + offset / total.max(1.0)))
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{FaunaFrame, Frame};

    const SPACING: f32 = 19.6;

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
    fn births_ease_apart_and_seeking_reconstructs_the_same_positions() {
        let r = replay();
        let point = Vec2::new(30.0, -12.0);
        let at_birth = positions(&r, 30.0, &[7, 9]);
        let later = positions(&r, 50.0, &[7, 9]);
        assert!(at_birth[0].1.distance(point) < 1.0);
        assert!((later[0].1.distance(later[1].1) - SPACING).abs() < 1e-3);
        assert!((positions(&r, 30.1, &[7, 9])[0].1 - at_birth[0].1).length() < 1.0);
        let _ = positions(&r, 60.0, &[7, 9]);
        assert_eq!(positions(&r, 50.0, &[7, 9]), later);
        assert_eq!(r.frames[1].fauna[0].x, 30.0);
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
