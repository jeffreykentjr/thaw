//! What the player's own scientist hears of the ground, the weather, their
//! hands and the instruments: everything a seat observes that has no cue in
//! the shared stream. It reads the seat's filtered frames only, so nothing
//! here can tell the player what the seat has not seen.

use bevy::prelude::*;

use super::bank::Sound;
use super::mix::{Bus, Class, Shot, Speaker, cue_shot};
use crate::playback::Playback;
use crate::replay::{Frame, Replay, ReplayRes};
use crate::seat::model::{SeatFrame, SeatFrames};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Moment {
    Quake,
    Surge,
    Cleanup,
    Storm,
    /// A deposit the seat had in view melts away.
    Melt,
    /// A living patch falls below what it needs to seed its neighbor, or
    /// grows back to it.
    PatchSpent,
    PatchBack,
    /// Snow or an icefall closes a trail in view. It clears again, or the
    /// scientist opens one from its control.
    TrailShut,
    TrailClear,
    ControlChime,
    /// Someone the player commands nears the end of what they can take, and
    /// then reaches it.
    Exposure,
    Turned,
    Treatment,
    Research,
    Build,
    /// The scientist's own radio relay is up.
    Relay,
    Repair,
    CargoIn,
    CargoOut,
    CargoCatch,
    Tired,
}

impl Moment {
    fn sound(self) -> Sound {
        match self {
            Moment::Quake => Sound::Quake,
            Moment::Surge => Sound::Surge,
            Moment::Cleanup => Sound::Cleanup,
            Moment::Storm => Sound::Storm,
            Moment::Melt => Sound::Melt,
            Moment::PatchSpent => Sound::PatchSpent,
            Moment::PatchBack => Sound::PatchBack,
            Moment::TrailShut => Sound::TrailShut,
            Moment::TrailClear => Sound::TrailClear,
            Moment::ControlChime => Sound::ControlChime,
            Moment::Exposure => Sound::Exposure,
            Moment::Turned => Sound::Turned,
            Moment::Treatment => Sound::Treatment,
            Moment::Research => Sound::Research,
            Moment::Build => Sound::Build,
            Moment::Relay => Sound::RelayUp,
            Moment::Repair => Sound::Repair,
            Moment::CargoIn => Sound::CargoIn,
            Moment::CargoOut => Sound::CargoOut,
            Moment::CargoCatch => Sound::CargoCatch,
            Moment::Tired => Sound::BreathTired,
        }
    }

    fn class(self) -> Class {
        match self {
            Moment::Quake
            | Moment::Surge
            | Moment::Melt
            | Moment::PatchSpent
            | Moment::Exposure
            | Moment::Turned => Class::Alert,
            _ => Class::Action,
        }
    }
}

/// Where a gauge turns amber.
const EXPOSURE_AMBER: f32 = 1.0 - crate::ui::tokens::LOW_FRACTION;

/// How far past the mark a patch must grow to sound as back. One picked again
/// and again hovers at the mark, and would sound lost and back every time.
const PATCH_MARGIN: f64 = 2.0;

fn middle(replay: &Replay, zones: &[u32]) -> Option<Vec2> {
    super::zones_center(replay, zones)
}

/// Weather where the scientist stands, or an icefall on the trail they walk.
fn in_storm(seen: &SeatFrame) -> bool {
    seen.icefall || seen.zone.is_some_and(|zone| seen.weather.contains(&zone))
}

/// Match the fast-forward warning. Only the briefing's public forecast
/// can give advance notice. Never play it after the surge has begun.
fn surge_coming(forecast: &[(u64, Vec<u32>)], before: u64, now: u64) -> bool {
    forecast.iter().any(|&(start, _)| {
        let warning = start.saturating_sub(120);
        before < warning && warning <= now && now < start
    })
}

/// The seat builds at its own position. An older relay or a simultaneous
/// build across the map says nothing about this scientist's work.
fn raised_relay(old: &Frame, new: &Frame, at: Option<Vec2>) -> bool {
    let mut built = new.structures.iter().filter(|s| {
        at.is_none_or(|p| p == Vec2::new(s.x, s.y))
            && !old.structures.iter().any(|prior| prior.id == s.id)
    });
    built.next().is_some_and(|s| s.kind == "comm_relay") && built.next().is_none()
}

/// What the seat's scientist newly met between two of its observations.
pub fn moments(
    replay: &Replay,
    before: (&Frame, &SeatFrame),
    after: (&Frame, &SeatFrame),
    own: usize,
    seeds: &super::Seeds,
) -> Vec<(Moment, Option<Vec2>)> {
    let mut out = Vec::new();
    let ((old, old_seen), (new, seen)) = (before, after);
    for event in &new.events {
        if event.kind.as_deref() != Some("disaster")
            || event.tick.is_none_or(|tick| tick > new.tick)
            || old
                .events
                .iter()
                .any(|e| e.kind == event.kind && e.tick == event.tick && e.zones == event.zones)
        {
            continue;
        }
        let moment = match event.effect.as_deref() {
            Some("structure_damage") => Moment::Quake,
            Some("biosphere_surge") => Moment::Surge,
            Some("pollution_cleanup") => Moment::Cleanup,
            _ => continue,
        };
        out.push((moment, middle(replay, &event.zones)));
    }
    if in_storm(seen) && !in_storm(old_seen) {
        out.push((Moment::Storm, None));
    }
    for (zone, _) in seen.melted.iter().filter(|(_, gone)| **gone) {
        if old_seen.melted.get(zone) == Some(&false) {
            out.push((Moment::Melt, middle(replay, &[*zone])));
        }
    }
    // Seeds pass at a whole number, which is also how the guide counts.
    for (zone, &keep) in &seeds.0 {
        let left = |f: &SeatFrame| Some(f64::from(f.patches.get(zone)?.round()));
        let (Some(was), Some(now)) = (left(old_seen), left(seen)) else {
            continue;
        };
        let moment = if was >= keep && now < keep {
            Moment::PatchSpent
        } else if was < keep + PATCH_MARGIN && now >= keep + PATCH_MARGIN {
            Moment::PatchBack
        } else {
            continue;
        };
        out.push((moment, middle(replay, &[*zone])));
    }
    // The storm itself says it to someone on the trail.
    let turned = |a: &SeatFrame, b: &SeatFrame| {
        b.snowed.iter().any(|r| {
            a.routes_seen.contains(r) && !a.snowed.contains(r) && b.routes_seen.contains(r)
        })
    };
    if turned(old_seen, seen) && !seen.icefall {
        out.push((Moment::TrailShut, None));
    } else if turned(seen, old_seen) && !old_seen.icefall {
        out.push((Moment::TrailClear, None));
    }
    // Whoever is selected, the player answers for everyone they command.
    let crossed = |mark: f32| {
        seen.exposure.iter().any(|(who, now)| {
            let was = old_seen.exposure.get(who);
            was.is_some_and(|was| *was < mark && *now >= mark)
        })
    };
    if crossed(1.0) {
        out.push((Moment::Turned, None));
    } else if crossed(EXPOSURE_AMBER) {
        out.push((Moment::Exposure, None));
    }
    if seen.quarantined.keys().any(|who| {
        (*who == own as u32 || seen.exposure.contains_key(who))
            && !old_seen.quarantined.contains_key(who)
    }) {
        out.push((Moment::Treatment, None));
    }
    if seen.research_count > old_seen.research_count {
        out.push((Moment::Research, None));
    }
    let (Some(was), Some(me)) = (old.agents.get(own), new.agents.get(own)) else {
        return out;
    };
    if super::just_selected(was, me) {
        return out;
    }
    if me.exhausted && !was.exhausted {
        out.push((Moment::Tired, None));
    }
    if me.last_result.as_deref() == Some("success")
        && me.last_tick.is_some_and(|tick| tick <= new.tick)
        && me.last_tick != was.last_tick
    {
        let at = me.x.zip(me.y).map(|(x, y)| Vec2::new(x, y));
        let sounds: &[Moment] = match me.last.as_deref() {
            Some("build") if raised_relay(old, new, at) => &[Moment::Relay],
            Some("build") => &[Moment::Build],
            Some("repair" | "maintain" | "maintenance") => &[Moment::Repair],
            // The opening may also be in view. Play one rush at the
            // scientist's control, followed by its confirmation chime.
            Some("interact") => {
                out.retain(|(moment, _)| *moment != Moment::TrailClear);
                &[Moment::TrailClear, Moment::ControlChime]
            }
            Some("take_raw") => &[Moment::CargoIn],
            Some("store_raw") => &[Moment::CargoOut],
            Some("give_raw") => &[Moment::CargoOut, Moment::CargoCatch],
            _ => return out,
        };
        out.extend(sounds.iter().map(|&moment| (moment, at)));
    }
    out
}

/// How loud a stalker growls at a scientist standing still, from the build of
/// its warning pose. A build of 1 is the charge, which has its own sound.
fn growl(build: f32) -> f32 {
    if build >= 1.0 {
        return 0.0;
    }
    ((build - 0.25) / 0.55).clamp(0.0, 1.0)
}

/// How loud the ground stirs: full where the scientist stands in a surge, low
/// while one runs elsewhere in view.
fn stirring(frame: &Frame, seen: &SeatFrame) -> f32 {
    let surge = |zone: &crate::replay::ZoneFrame| {
        seen.zones.get(&zone.id) == Some(&crate::overlay_fog::FogState::InView)
            && crate::worldstate::surging(zone.bio, zone.thaw) > 0.0
    };
    let mut gain: f32 = 0.0;
    for zone in frame.zones.iter().flatten().filter(|z| surge(z)) {
        gain = gain.max(if seen.zone == Some(zone.id) { 1.0 } else { 0.4 });
    }
    gain
}

/// The boot sound for the ground the scientist stands on.
pub fn footing(terrain: Option<&str>) -> Sound {
    match terrain {
        Some("thawing" | "thawed" | "flooded" | "overgrown") => Sound::StepWet,
        _ => Sound::StepSnow,
    }
}

/// Which stride the walk bob is on: a boot lands at the bottom of each dip.
pub fn stride(seconds: f64) -> i64 {
    (seconds * crate::ego::BOB_STEPS_HZ as f64 + 0.25).floor() as i64
}

#[derive(Default)]
pub struct Heard {
    tick: Option<(u64, u64)>,
    stride: i64,
}

#[allow(clippy::too_many_arguments)]
pub(super) fn field(
    time: Res<Time>,
    replay: Res<ReplayRes>,
    playback: Res<Playback>,
    frames: Option<Res<SeatFrames>>,
    seat: Option<Res<crate::seat::SeatRes>>,
    rig: Option<Res<crate::camera::CameraRig>>,
    mix: Res<super::AudioMix>,
    seeds: Res<super::Seeds>,
    mut audio: ResMut<super::AudioState>,
    mut output: NonSendMut<super::Output>,
    mut last: Local<Heard>,
    mut notices: Option<ResMut<crate::ui::toasts::ToastQueue>>,
) {
    let (Some(frames), Some(seat)) = (frames, seat) else {
        return;
    };
    let Some(own) = seat.seat().map(|id| id as usize) else {
        return;
    };
    let now = stride(time.elapsed_secs_f64());
    let landed = now != std::mem::replace(&mut last.stride, now);
    let (Some(frame), Some(seen)) = (replay.try_frame(playback.tick), frames.at(playback.tick))
    else {
        last.tick = None;
        return;
    };
    let heard = last.tick.replace((replay.timeline(), seen.tick));
    let mut speaker = output.speaker(&mix);
    if let Some(speaker) = speaker.as_deref_mut() {
        let storm = audio.active && in_storm(seen);
        speaker.layer(
            super::Layer::Storm,
            if storm { 0.8 } else { 0.0 },
            0.0,
            super::mix::OPEN,
        );
    }
    if let Some(speaker) = speaker.as_deref_mut() {
        let gain = if audio.active {
            stirring(frame, seen)
        } else {
            0.0
        };
        speaker.layer(super::Layer::Surge, gain, 0.0, super::mix::OPEN);
    }
    let listener = audio.listener.unwrap_or_else(|| super::whole_map(&replay));
    if let Some(speaker) = speaker.as_deref_mut() {
        let watched = crate::art::threat::watching(&replay, own, playback.tick)
            .filter(|_| audio.active)
            .and_then(|(id, build)| {
                let animal = frame.fauna.iter().find(|f| f.id == id)?;
                Some((growl(build), Vec2::new(animal.x, animal.y)))
            });
        let (gain, pan, cutoff) = watched.map_or((0.0, 0.0, super::mix::OPEN), |(gain, at)| {
            (gain, listener.place(at, 1.0).1, listener.cutoff(at, 2.0))
        });
        speaker.layer(super::Layer::Warning, gain, pan, cutoff);
    }
    if !audio.active {
        return;
    }
    // A seek or a reconnect starts again from what is there.
    if let Some((generation, tick)) = heard
        && generation == replay.timeline()
        && tick < seen.tick
        && seen.tick - tick <= 120
        && let (Some(old), Some(old_seen)) = (replay.try_frame(tick as f32), frames.at(tick as f32))
    {
        if surge_coming(&seat.surges, tick, seen.tick)
            && mix.enabled
            && mix.effects_on
            && mix.radio > 0.
            && let Some(speaker) = speaker.as_deref_mut()
        {
            speaker.surge_hiss();
        }
        let found = moments(&replay, (old, old_seen), (frame, seen), own, &seeds);
        let melt = found.iter().any(|(m, _)| *m == Moment::Melt);
        for (moment, at) in found {
            super::note_moment(moment);
            // Use the same observed success and seek guards with or without sound.
            if matches!(moment, Moment::CargoCatch | Moment::Repair)
                && let Some(queue) = notices.as_deref_mut()
                && let Some(notice) = crate::ui::toasts::field_receipt(old, frame, own)
            {
                queue.push(notice);
            }
            if moment.class() == Class::Alert {
                audio.duck.trigger();
            }
            if let Some(speaker) = speaker.as_deref_mut() {
                let mut shot = cue_shot(&listener, moment.class(), at);
                shot.delay = match moment {
                    // The delivery that earned it lands first.
                    Moment::Research => 1.5,
                    Moment::CargoCatch => 0.15,
                    Moment::ControlChime => 2.0,
                    // The load comes free, then the patch gives way.
                    Moment::PatchSpent => 0.7,
                    // An icefall can start with a melt: the ice comes down first.
                    Moment::TrailShut if melt => 3.5,
                    _ => shot.delay,
                };
                let _ = speaker.play(moment.sound(), Bus::World, shot);
            }
        }
    }
    let Some(speaker) = speaker else {
        return;
    };
    if landed && rig.is_some_and(|r| r.mode.is_ego()) {
        let walk = crate::ego::walk_amount(&replay, own, playback.tick);
        if walk > 0.3 {
            let shot = Shot {
                pan: if now % 2 == 0 { 0.1 } else { -0.1 },
                // Nobody walks like a clock.
                delay: 0.02 + 0.02 * (now as f32 * 2.4).sin(),
                ..Shot::flat(walk * (1.0 + 0.18 * (now as f32 * 1.7).sin()))
            };
            let _ = speaker.play(footing(seen.terrain.as_deref()), Bus::World, shot);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{AgentFrame, EventFrame};

    fn pair() -> (Frame, SeatFrame) {
        (
            Frame {
                tick: 10,
                agents: vec![AgentFrame::default(); 2],
                ..default()
            },
            SeatFrame {
                tick: 10,
                zone: Some(1),
                ..default()
            },
        )
    }

    fn heard(old: &(Frame, SeatFrame), new: &(Frame, SeatFrame)) -> Vec<Moment> {
        let seeds = super::super::Seeds([(7, 15.0)].into());
        moments(
            &Replay::default(),
            (&old.0, &old.1),
            (&new.0, &new.1),
            0,
            &seeds,
        )
        .into_iter()
        .map(|(m, _)| m)
        .collect()
    }

    #[test]
    fn an_observed_disaster_sounds_once() {
        let old = pair();
        let mut new = pair();
        new.0.tick = 20;
        new.0.events.push(EventFrame {
            kind: Some("disaster".into()),
            effect: Some("structure_damage".into()),
            tick: Some(15),
            zones: vec![1],
            ..default()
        });
        assert_eq!(heard(&old, &new), [Moment::Quake]);
        assert!(heard(&new, &new).is_empty());
    }

    #[test]
    fn a_stalker_growls_louder_until_it_charges() {
        assert_eq!(growl(0.2), 0.0, "a pause is no reason to growl");
        assert!(growl(0.5) > 0.0 && growl(0.8) > growl(0.5));
        assert_eq!(growl(1.0), 0.0, "the charge has its own sound");
    }

    #[test]
    fn an_icefall_sounds_on_the_trail_it_slows() {
        let (clear, mut slowed) = (pair(), pair());
        slowed.1.zone = None;
        slowed.1.icefall = true;
        assert_eq!(heard(&clear, &slowed), [Moment::Storm]);
        assert!(heard(&slowed, &slowed).is_empty());
    }

    #[test]
    fn a_trail_in_view_sounds_as_it_shuts_and_clears() {
        let (mut open, mut shut) = (pair(), pair());
        shut.1.routes_seen.extend([2, 3]);
        shut.1.snowed.extend([2, 3]);
        assert!(heard(&open, &shut).is_empty(), "first seen already shut");
        open.1.routes_seen.extend([2, 3]);
        assert_eq!(heard(&open, &shut), [Moment::TrailShut], "one for both");
        assert!(heard(&shut, &shut).is_empty());
        assert_eq!(heard(&shut, &open), [Moment::TrailClear]);
        shut.1.icefall = true;
        assert_eq!(heard(&open, &shut), [Moment::Storm]);
        assert!(heard(&shut, &open).is_empty(), "the storm fades instead");
    }

    #[test]
    fn opening_a_visible_trail_plays_one_rush_at_the_control() {
        let (mut shut, mut open) = (pair(), pair());
        shut.1.routes_seen.insert(2);
        shut.1.snowed.insert(2);
        open.1.routes_seen.insert(2);
        let me = &mut open.0.agents[0];
        me.last = Some("interact".into());
        me.last_tick = Some(10);
        me.last_result = Some("success".into());
        me.x = Some(4.);
        me.y = Some(6.);
        let sounds = moments(
            &Replay::default(),
            (&shut.0, &shut.1),
            (&open.0, &open.1),
            0,
            &super::super::Seeds::default(),
        );
        let at = Some(Vec2::new(4., 6.));
        assert_eq!(
            sounds,
            [(Moment::TrailClear, at), (Moment::ControlChime, at)]
        );
    }

    #[test]
    fn the_radio_warns_once_when_the_announced_surge_is_close() {
        let forecast = [(600, vec![100, 135]), (1050, vec![135])];
        assert!(!surge_coming(&[], 479, 480));
        assert!(!surge_coming(&forecast, 460, 479));
        assert!(surge_coming(&forecast, 479, 480));
        assert!(!surge_coming(&forecast, 480, 490));
        assert!(!surge_coming(&forecast, 470, 600));
        assert!(!surge_coming(&forecast, 600, 590));
        assert!(surge_coming(&forecast, 922, 945));
    }

    #[test]
    fn a_surge_stirs_while_it_is_in_view() {
        use crate::overlay_fog::FogState;
        let mut now = pair();
        let zone = |bio: f32| crate::replay::ZoneFrame {
            id: 4,
            terrain: "overgrown".into(),
            thaw: 0.0,
            bio,
        };
        now.0.zones = Some(vec![zone(0.5)]);
        assert_eq!(stirring(&now.0, &now.1), 0.0, "out of view");
        now.1.zones.insert(4, FogState::InView);
        assert_eq!(stirring(&now.0, &now.1), 0.4, "elsewhere");
        now.1.zone = Some(4);
        assert_eq!(stirring(&now.0, &now.1), 1.0);
        now.0.zones = Some(vec![zone(0.0)]);
        assert_eq!(stirring(&now.0, &now.1), 0.0, "over");
    }

    #[test]
    fn a_melt_sounds_once_and_only_when_seen_whole_before() {
        let (mut whole, mut gone) = (pair(), pair());
        assert!(heard(&whole, &gone).is_empty());
        gone.1.melted.insert(4, true);
        assert!(heard(&whole, &gone).is_empty(), "first seen already gone");
        whole.1.melted.insert(4, false);
        assert_eq!(heard(&whole, &gone), [Moment::Melt]);
        assert!(heard(&gone, &gone).is_empty());
    }

    #[test]
    fn a_patch_sounds_when_it_stops_and_starts_seeding() {
        let with = |zone, left| {
            let mut f = pair();
            f.1.patches.insert(zone, left);
            f
        };
        let (half, under) = (with(7, 15.0), with(7, 14.0));
        assert_eq!(heard(&half, &under), [Moment::PatchSpent]);
        assert!(heard(&under, &half).is_empty(), "still at the mark");
        assert_eq!(heard(&half, &with(7, 17.0)), [Moment::PatchBack]);
        assert!(heard(&with(7, 30.0), &half).is_empty(), "half still seeds");
        assert!(heard(&under, &with(7, 9.0)).is_empty(), "once");
        assert!(heard(&pair(), &under).is_empty(), "first seen like this");
        assert!(
            heard(&with(8, 20.0), &with(8, 1.0)).is_empty(),
            "no seeding"
        );
    }

    #[test]
    fn a_storm_sounds_where_the_scientist_stands() {
        let old = pair();
        let mut new = pair();
        new.1.weather.insert(2);
        assert!(heard(&old, &new).is_empty(), "weather somewhere else");
        new.1.zone = Some(2);
        assert_eq!(heard(&old, &new), [Moment::Storm], "walking into it");
    }

    #[test]
    fn a_build_sounds_like_the_new_structure_at_the_builders_feet() {
        let structure = |id, kind: &str, x| crate::replay::StructureFrame {
            id,
            kind: kind.into(),
            x,
            y: 0.,
            hp: 1.,
            op: true,
        };
        let mut old = pair();
        old.0.structures.push(structure(9, "comm_relay", 4.));
        let mut new = old.clone();
        let me = &mut new.0.agents[0];
        me.x = Some(4.);
        me.y = Some(0.);
        me.last = Some("build".into());
        me.last_result = Some("success".into());
        me.last_tick = Some(10);
        assert_eq!(heard(&old, &new), [Moment::Build]);
        new.0.structures.push(structure(12, "comm_relay", 80.));
        new.0.structures.push(structure(10, "field_station", 4.));
        assert_eq!(heard(&old, &new), [Moment::Build]);
        new.0.structures[1].kind = "field_station".into();
        new.0.structures[2].kind = "comm_relay".into();
        assert_eq!(heard(&old, &new), [Moment::Relay]);
    }

    #[test]
    fn only_the_scientists_own_work_and_state_sound() {
        let old = pair();
        let mut new = pair();
        for (i, action) in ["build", "repair"].into_iter().enumerate() {
            new.0.agents[i].last = Some(action.into());
            new.0.agents[i].last_result = Some("success".into());
            new.0.agents[i].last_tick = Some(9);
        }
        new.1.quarantined.insert(1, 90);
        assert_eq!(heard(&old, &new), [Moment::Build]);
        new.0.structures.push(crate::replay::StructureFrame {
            id: 3,
            kind: "comm_relay".into(),
            x: 0.0,
            y: 0.0,
            hp: 1.0,
            op: true,
        });
        assert_eq!(heard(&old, &new), [Moment::Relay]);
        new.0.agents[0].last = Some("interact".into());
        assert_eq!(
            heard(&old, &new),
            [Moment::TrailClear, Moment::ControlChime]
        );
        new.0.agents[0].last = Some("store_raw".into());
        assert_eq!(heard(&old, &new), [Moment::CargoOut]);
        new.0.agents[0].last = Some("give_raw".into());
        assert_eq!(heard(&old, &new), [Moment::CargoOut, Moment::CargoCatch]);
        assert!(heard(&new, &new).is_empty(), "same receipt");
        new.0.agents[0].own_action_observed = true;
        assert!(heard(&old, &new).is_empty(), "finished before the switch");
        new.0.agents[0].own_action_observed = false;
        new.0.agents[0].last_result = Some("failed".into());
        assert!(heard(&old, &new).is_empty());
    }

    #[test]
    fn the_exposure_warning_reads_only_the_gauges_the_player_has() {
        let mut old = pair();
        old.1.exposure = [(0, 0.1), (1, 0.6)].into();
        let mut new = pair();
        new.0.agents[0].corruption = Some("blending".into());
        assert!(heard(&old, &new).is_empty(), "a phase never sounds");
        new.1.exposure = [(0, 0.1), (1, 0.75)].into();
        assert_eq!(heard(&old, &new), [Moment::Exposure]);
        let later = (
            new.0.clone(),
            SeatFrame {
                exposure: [(0, 0.1), (1, 0.9)].into(),
                ..new.1.clone()
            },
        );
        assert!(heard(&new, &later).is_empty());
        let mut turned = later.clone();
        turned.1.exposure.insert(1, 1.0);
        assert_eq!(heard(&later, &turned), [Moment::Turned]);
        assert_eq!(heard(&old, &turned), [Moment::Turned], "one, not both");
        let mut treated = later.clone();
        treated.1.quarantined.insert(1, 90);
        assert_eq!(heard(&later, &treated), [Moment::Treatment]);
    }

    #[test]
    fn boots_follow_the_ground_and_the_stride() {
        assert_eq!(footing(Some("frozen")), Sound::StepSnow);
        assert_eq!(footing(Some("thawed")), Sound::StepWet);
        let landings =
            (0..1000).filter(|i| stride(*i as f64 / 100.) != stride((*i + 1) as f64 / 100.));
        assert_eq!(landings.count(), 19, "ten seconds at the bob's rate");
    }
}
