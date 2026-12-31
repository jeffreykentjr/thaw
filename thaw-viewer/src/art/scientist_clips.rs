//! Which clips a scientist's rig plays, and how they blend, from the replay
//! alone. Each recorded frame maps to a clip state (walk, run, carry walk,
//! kneeling work, deposit, and so on); the blend at a tick is rebuilt from
//! the states of the frames just before it, so pause, seek and a second
//! capture of the same tick give the same pose. Nothing advances from wall
//! time.
//!
//! The five clips the suits were built with stay in each suit GLB. The
//! library clips (retargeted from the CC0 Universal Animation Library by
//! `tools/viewer/retarget_humanoid.py`) live once in `LIBRARY`, on the same
//! skeleton, and play on every suit by bone name.

use std::collections::HashSet;

use bevy::animation::AnimationTargetId;
use bevy::prelude::*;

use super::iso_world::AgentMotion;

/// The shared library clip file.
pub(super) const LIBRARY: &str = "embedded://mesh/thaw_scientist_clips.glb";

/// One full run cycle covers this many walk strides. The planted foot of the
/// retargeted jog is passed over at 53 world units a cycle, but a suit breaks
/// into the run well below its full speed, where strides that long would
/// float. This is between the two, and close enough to the first for the
/// boots to hold their ground (`fx::footing`).
pub(super) const RUN_STRIDE: f64 = 2.4;
/// The run clip's phase at which the left foot is furthest forward, where
/// the walk's is at zero, so a walk-to-run blend keeps the feet in step.
pub(super) const RUN_PHASE: f32 = 0.964;
/// Above this observed ground speed (world units per simulated second) a
/// scientist runs. The walk clip covers its stride naturally at about 13.5
/// and the run at about 30, so this is near their midpoint.
pub(super) const RUN_SPEED: f32 = 22.0;
/// Below this speed a drawn suit walks. The run has both boots off the ground
/// for most of its stride, and a stride run slower than this hangs there.
pub(super) const JOG_SPEED: f32 = 120.0;
/// The speed at which the run has its whole stride (`RUN_STRIDE`).
pub(super) const FULL_RUN_SPEED: f32 = 200.0;
/// The drawn body's speed is measured over this many seconds of its eased
/// path, which already averages the recorded travel.
pub(super) const SPEED_SPAN: f32 = 0.1;
/// Drawn body speeds (world units per simulated second) at which the legs
/// start, while the body speeds up, and stop, while it slows down. The walk
/// clip covers its stride naturally near 13.5.
pub(super) const START_SPEED: f32 = 2.0;
pub(super) const STOP_SPEED: f32 = 8.0;
/// The speed a drawn suit's legs start at. A suit eased or pushed along more
/// slowly than this takes steps on the spot (`fx::footing`).
pub(super) const STRIDE_SPEED: f32 = 30.0;
/// The speed they stop at. The drawn suit eases in to its place over many
/// ticks, and a stride played that slowly hangs in the air.
pub(super) const STRIDE_STOP: f32 = 50.0;
/// The legs also stop once the slowing body would halt within this many
/// seconds, however fast it still is.
pub(super) const STOP_LEAD: f32 = 0.22;
/// How fast the kneel's descent plays: a gather takes about 0.75 seconds, so
/// at its own 0.8 the scientist would never get down to work.
const KNEEL_SPEED: f32 = 1.6;
/// How far back the blend looks for the state's start, in seconds. Longer
/// states only loop, so they need no start.
pub(super) const LOOKBACK: f32 = 5.0;
/// The spacing in seconds of the fixed grid the recent states are read on.
pub(super) const GRID: f32 = 1.0 / 30.0;
/// After this long at rest the idle turns into the look-around idle. With
/// its blend, a rise before it and the rest grace it must finish inside
/// `LOOKBACK`, or a rest whose start leaves the lookback would jump.
const IDLE_LOOK_AFTER: f32 = 3.0;
const IDLE_LOOK_BLEND: f32 = 0.6;
/// A rest shorter than this, in seconds, does not interrupt the work or
/// walk around it.
const REST_GRACE: f32 = 0.12;
/// The blend from a one-shot entry clip into the state's loop.
const ENTER_BLEND: f32 = 0.15;

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub(crate) enum Clip {
    Idle,
    Walk,
    Interact,
    Punch,
    Wave,
    CarryWalk,
    IdleLook,
    KneelDown,
    KneelUp,
    KneelWork,
    PickUp,
    Push,
    Run,
    Talk,
}

/// Where a clip is stored: the index among the suit GLB's animations, or
/// among the library's.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum ClipSource {
    Suit(usize),
    Library(usize),
}

impl Clip {
    /// The animation graph's node order.
    pub(crate) const ALL: [Clip; 14] = [
        Clip::Idle,
        Clip::Walk,
        Clip::Interact,
        Clip::Punch,
        Clip::Wave,
        Clip::CarryWalk,
        Clip::IdleLook,
        Clip::KneelDown,
        Clip::KneelUp,
        Clip::KneelWork,
        Clip::PickUp,
        Clip::Push,
        Clip::Run,
        Clip::Talk,
    ];

    pub(crate) fn index(self) -> usize {
        Clip::ALL.iter().position(|c| *c == self).unwrap_or(0)
    }

    /// The exporters write animations in name order, which these follow.
    pub(crate) fn source(self) -> ClipSource {
        match self {
            Clip::Idle => ClipSource::Suit(0),
            Clip::Interact => ClipSource::Suit(1),
            Clip::Punch => ClipSource::Suit(2),
            Clip::Walk => ClipSource::Suit(3),
            Clip::Wave => ClipSource::Suit(4),
            Clip::CarryWalk => ClipSource::Library(0),
            Clip::IdleLook => ClipSource::Library(1),
            Clip::KneelDown => ClipSource::Library(2),
            Clip::KneelUp => ClipSource::Library(3),
            Clip::KneelWork => ClipSource::Library(4),
            Clip::PickUp => ClipSource::Library(5),
            Clip::Push => ClipSource::Library(6),
            Clip::Run => ClipSource::Library(7),
            Clip::Talk => ClipSource::Library(8),
        }
    }

    /// The glTF animation name, checked against the files in the tests.
    #[cfg(test)]
    fn gltf_name(self) -> &'static str {
        match self {
            Clip::Idle => "CharacterArmature|Idle_Neutral",
            Clip::Walk => "CharacterArmature|Walk",
            Clip::Interact => "CharacterArmature|Interact",
            Clip::Punch => "CharacterArmature|Punch_Right",
            Clip::Wave => "CharacterArmature|Wave",
            Clip::CarryWalk => "Carry_Walk",
            Clip::IdleLook => "Idle_Look",
            Clip::KneelDown => "Kneel_Down",
            Clip::KneelUp => "Kneel_Up",
            Clip::KneelWork => "Kneel_Work",
            Clip::PickUp => "Pick_Up",
            Clip::Push => "Push",
            Clip::Run => "Run",
            Clip::Talk => "Talk",
        }
    }

    /// Length in seconds of the one-shot clips, whose timing the blend plans
    /// around. Checked against the files in the tests.
    fn seconds(self) -> f32 {
        match self {
            Clip::KneelDown => 0.8,
            Clip::KneelUp => 0.7,
            Clip::PickUp => 0.833,
            _ => 0.0,
        }
    }

    /// How fast a one-shot clip plays as it leads into its state.
    fn lead_speed(self) -> f32 {
        match self {
            Clip::KneelDown => KNEEL_SPEED,
            _ => 1.0,
        }
    }

    /// Seconds a one-shot clip takes to lead into its state.
    fn lead_seconds(self) -> f32 {
        self.seconds() / self.lead_speed()
    }
}

/// The joints that carry a standing suit: its pelvis, legs and feet.
const STANCE: [&[&str]; 7] = [
    &["Body"],
    &["Body", "UpperLeg.L"],
    &["Body", "UpperLeg.L", "LowerLeg.L"],
    &["Body", "UpperLeg.R"],
    &["Body", "UpperLeg.R", "LowerLeg.R"],
    &["Foot.L"],
    &["Foot.R"],
];

/// The clips a suit rests in that the library poses with one foot far behind
/// the other: a suit at rest slid into what looked like a stride held forever.
pub(super) const RESTING: [Clip; 2] = [Clip::IdleLook, Clip::Talk];

/// `clip` on the legs of `idle`.
fn standing(clip: &AnimationClip, idle: &AnimationClip) -> AnimationClip {
    let mut clip = clip.clone();
    for joint in STANCE {
        let names = ["CharacterArmature", "Root"].iter().chain(joint);
        let path: Vec<Name> = names.map(|n| Name::new(*n)).collect();
        let target = AnimationTargetId::from_names(path.iter());
        if let Some(curves) = idle.curves_for_target(target) {
            clip.curves_mut().insert(target, curves.clone());
        }
    }
    clip
}

/// Fill in each suit's resting clips once their files load. They are clips of
/// their own: changing a loaded one would respawn every suit that holds it.
pub(crate) fn build_resting_clips(
    rigs: Query<&super::iso_world::RigAnimation>,
    mut clips: ResMut<Assets<AnimationClip>>,
    mut done: Local<HashSet<AssetId<AnimationClip>>>,
) {
    for rig in &rigs {
        for (clip, source) in RESTING.into_iter().zip(rig.resting_sources()) {
            let id = rig.clip(clip).id();
            // The empty clip must be in place first, or it would replace this.
            if done.contains(&id) || !clips.contains(id) {
                continue;
            }
            let (Some(source), Some(idle)) = (clips.get(source), clips.get(rig.clip(Clip::Idle)))
            else {
                continue;
            };
            let built = standing(source, idle);
            if clips.insert(id, built).is_ok() {
                done.insert(id);
            }
        }
    }
}

/// What a scientist's body is doing at one recorded frame.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum ClipState {
    Idle,
    Exhausted,
    Walk,
    CarryWalk,
    Run,
    /// Processing at a station or repairing a structure, standing.
    StandWork,
    /// Gathering from a ground node, kneeling.
    Kneel,
    Build,
    Deposit,
    Repel,
    Wave,
    Talk,
}

impl ClipState {
    /// The state for an observed motion. `carrying` is the scientist's own
    /// recorded inventory, `speed` its observed ground speed.
    pub(crate) fn from_motion(motion: AgentMotion, carrying: bool, speed: f32) -> Self {
        match motion {
            AgentMotion::Walk if speed > RUN_SPEED => ClipState::Run,
            AgentMotion::Walk if carrying => ClipState::CarryWalk,
            AgentMotion::Walk => ClipState::Walk,
            AgentMotion::Gather => ClipState::Kneel,
            AgentMotion::Process | AgentMotion::Repair => ClipState::StandWork,
            AgentMotion::Build => ClipState::Build,
            AgentMotion::Deposit => ClipState::Deposit,
            AgentMotion::Repel => ClipState::Repel,
            AgentMotion::Quarantine => ClipState::Wave,
            AgentMotion::Message => ClipState::Talk,
            AgentMotion::Exhausted => ClipState::Exhausted,
            AgentMotion::Idle => ClipState::Idle,
        }
    }

    /// The one-shot clip that leads in, and whether it plays backward.
    fn enter(self) -> Option<(Clip, bool)> {
        match self {
            ClipState::Kneel => Some((Clip::KneelDown, false)),
            // Setting the load down is the pick-up played in reverse.
            ClipState::Deposit => Some((Clip::PickUp, true)),
            _ => None,
        }
    }

    /// The one-shot clip that plays after the state ends.
    fn exit(self) -> Option<Clip> {
        match self {
            ClipState::Kneel => Some(Clip::KneelUp),
            _ => None,
        }
    }

    fn hold(self) -> (Clip, Phase) {
        let looping = |rate| Phase::Looping { rate };
        match self {
            ClipState::Idle => (Clip::Idle, looping(0.7)),
            ClipState::Exhausted => (Clip::Idle, looping(0.45)),
            ClipState::Walk => (
                Clip::Walk,
                Phase::Gait {
                    stride: 1.0,
                    offset: 0.0,
                },
            ),
            ClipState::CarryWalk => (
                Clip::CarryWalk,
                Phase::Gait {
                    stride: 1.0,
                    offset: 0.0,
                },
            ),
            ClipState::Run => (
                Clip::Run,
                Phase::Gait {
                    stride: RUN_STRIDE,
                    offset: RUN_PHASE,
                },
            ),
            // A builder's hands go to the scaffold from here (`fx::beats`).
            ClipState::StandWork | ClipState::Build | ClipState::Deposit => {
                (Clip::Interact, looping(1.0))
            }
            ClipState::Kneel => (Clip::KneelWork, looping(1.0)),
            ClipState::Repel => (Clip::Punch, looping(1.0)),
            ClipState::Wave => (Clip::Wave, looping(0.9)),
            ClipState::Talk => (Clip::Talk, looping(1.0)),
        }
    }

    fn is_gait(self) -> bool {
        matches!(
            self,
            ClipState::Walk | ClipState::CarryWalk | ClipState::Run
        )
    }
}

/// The crossfade from one state into the next, in seconds: gait changes
/// ease slowly so the feet stay in step, a repel strikes quickly, and the
/// rest use the rig's original short blend.
fn fade(from: ClipState, to: ClipState) -> f32 {
    match (from, to) {
        (a, b) if a.is_gait() && b.is_gait() => 0.3,
        (_, ClipState::Repel) => 0.08,
        (_, ClipState::Kneel | ClipState::Deposit) => 0.12,
        (ClipState::Kneel, _) => 0.15,
        // Feet come down with the body, not after it.
        (a, _) if a.is_gait() => 0.15,
        _ => 0.18,
    }
}

/// How a clip's sample time is found.
#[derive(Clone, Copy, Debug, PartialEq)]
pub(crate) enum Phase {
    /// Locked to observed travel: the fraction of a cycle `stride` walk
    /// strides long, shifted by `offset`.
    Gait { stride: f64, offset: f32 },
    /// Replay seconds times `rate`, wrapped to the clip, for loops.
    Looping { rate: f32 },
    /// This many seconds into the clip.
    At(f32),
    /// This many seconds before the clip's end, for a reversed one-shot.
    FromEnd(f32),
}

/// One weighted clip of a blend.
#[derive(Clone, Copy, Debug, PartialEq)]
pub(crate) struct Layer {
    pub clip: Clip,
    pub phase: Phase,
    pub weight: f32,
}

/// The pose of state `state` `elapsed` seconds after it began.
fn own(state: ClipState, elapsed: f32) -> Vec<Layer> {
    let (hold, phase) = state.hold();
    let mut layers = Vec::with_capacity(2);
    let lead = state
        .enter()
        .map(|(clip, reverse)| (clip, reverse, clip.lead_seconds()));
    if let Some((clip, reverse, length)) = lead
        && elapsed < length + ENTER_BLEND
    {
        let t = elapsed.clamp(0.0, length) * clip.lead_speed();
        let w = if elapsed < length {
            1.0
        } else {
            1.0 - (elapsed - length) / ENTER_BLEND
        };
        let lead_phase = if reverse {
            Phase::FromEnd(t)
        } else {
            Phase::At(t)
        };
        layers.push(Layer {
            clip,
            phase: lead_phase,
            weight: w,
        });
        layers.push(Layer {
            clip: hold,
            phase,
            weight: 1.0 - w,
        });
        return layers;
    }
    if state == ClipState::Idle && elapsed >= IDLE_LOOK_AFTER {
        let w = ((elapsed - IDLE_LOOK_AFTER) / IDLE_LOOK_BLEND).clamp(0.0, 1.0);
        layers.push(Layer {
            clip: Clip::IdleLook,
            phase: Phase::Looping { rate: 1.0 },
            weight: w,
        });
        layers.push(Layer {
            clip: hold,
            phase,
            weight: 1.0 - w,
        });
        return layers;
    }
    layers.push(Layer {
        clip: hold,
        phase,
        weight: 1.0,
    });
    layers
}

fn scaled(layers: Vec<Layer>, by: f32) -> impl Iterator<Item = Layer> {
    layers.into_iter().map(move |l| Layer {
        weight: l.weight * by,
        ..l
    })
}

/// The blend at `now` from recent states, newest first: `(tick, state)` for
/// the current tick, then every earlier frame within `LOOKBACK` and the
/// first one before it. The first entry is the current state. A run of one
/// state with nothing before it counts as long settled. Weights sum to one;
/// each clip appears once per time it is sampled at.
pub(crate) fn blend(states: &[(f32, ClipState)], now: f32, tick_rate: f32) -> Vec<Layer> {
    let rate = tick_rate.max(1.0);
    blend_settled(&settle(states, now, rate), now, rate, BLEND_DEPTH)
}

/// How many earlier transitions a crossfade may still be carrying: each
/// level is a state change within the fade before it.
const BLEND_DEPTH: usize = 4;
/// The blend from a finished exit clip into the next state's own pose.
const EXIT_BLEND: f32 = 0.15;

/// The blend at `now` of settled states. A new state fades in from the
/// whole pose the history before it would show at `now`, including any
/// crossfade, entry or exit that pose was itself still playing, so no clip
/// ever cuts in or out.
fn blend_settled(states: &[(f32, ClipState)], now: f32, rate: f32, depth: usize) -> Vec<Layer> {
    let Some(&(_, current)) = states.first() else {
        return own(ClipState::Idle, f32::INFINITY);
    };
    // The current state began at the oldest sample of its unbroken run; if
    // the run reaches past the lookback it is treated as long settled.
    let run = states.iter().take_while(|(_, s)| *s == current).count();
    let Some(&(_, previous)) = states.get(run) else {
        return own(current, f32::INFINITY);
    };
    let started = states[run - 1].0;
    let elapsed = (now - started).max(0.0) / rate;
    // How long the previous state had run when this one began.
    let before = &states[run..];
    let lasted = before
        .iter()
        .position(|(_, s)| *s != previous)
        .map_or(f32::INFINITY, |n| {
            (started - before[n - 1].0).max(0.0) / rate
        });
    let target = own_after(previous, lasted, current, elapsed);
    let length = fade(previous, current);
    if elapsed >= length {
        return merge(target);
    }
    let from = if depth == 0 {
        own(previous, f32::INFINITY)
    } else {
        blend_settled(before, now, rate, depth - 1)
    };
    let w = elapsed / length;
    let mut layers: Vec<Layer> = scaled(from, 1.0 - w).collect();
    layers.extend(scaled(target, w));
    merge(layers)
}

/// The pose of `current` `elapsed` seconds after it followed `previous`,
/// which had run for `lasted` seconds. After a state with an exit clip (the
/// kneel) the exit plays first. A scientist who sets off walking is up within
/// the moment the drawn body waits for it (`motion_plan::suit_tick`), and
/// a kneel cut short in its descent rises from the depth it reached.
fn own_after(previous: ClipState, lasted: f32, current: ClipState, elapsed: f32) -> Vec<Layer> {
    let Some(exit) = previous.exit() else {
        return own(current, elapsed);
    };
    let length = exit.seconds();
    // The clip rests on the knee before it rises. One who sets off has done
    // with that.
    let (speed, skip) = if current.is_gait() {
        (2.0, 0.4 * length)
    } else {
        (1.0, 0.0)
    };
    let start = match previous.enter() {
        Some((lead, false)) if lasted < lead.lead_seconds() => {
            (1.0 - lasted / lead.lead_seconds()).clamp(0.0, 1.0) * length
        }
        _ => 0.0,
    }
    .max(skip);
    let rising = (length - start) / speed;
    if elapsed >= rising + EXIT_BLEND {
        return own(current, elapsed - rising);
    }
    let w = if elapsed < rising {
        1.0
    } else {
        1.0 - (elapsed - rising) / EXIT_BLEND
    };
    let mut layers = vec![Layer {
        clip: exit,
        phase: Phase::At((start + elapsed * speed).min(length)),
        weight: w,
    }];
    layers.extend(scaled(own(current, (elapsed - rising).max(0.0)), 1.0 - w));
    layers
}

/// Treat a rest or deposit shorter than `REST_GRACE` as a continuation of
/// the work before it (not a gait: a stop is judged on the body's speed).
/// Work actions are recorded with gaps of a few ticks between repeats
/// (a process, two idle ticks, the next process), and a deposit is often
/// shown for a single frame between them; without this the suit would
/// start to stand down and snap back at every gap. It reads only
/// the states at or before `now`, so a rest takes effect `REST_GRACE` late
/// and its blend starts then.
fn settle(states: &[(f32, ClipState)], now: f32, rate: f32) -> Vec<(f32, ClipState)> {
    let mut out = states.to_vec();
    // Walk oldest to newest so a relabeled run passes its state on.
    let mut i = out.len();
    while i > 0 {
        let end = i;
        let state = out[end - 1].1;
        while i > 0 && out[i - 1].1 == state {
            i -= 1;
        }
        let start_tick = out[end - 1].0;
        let next_tick = if i == 0 { now } else { out[i - 1].0 };
        let short = (next_tick - start_tick) / rate < REST_GRACE;
        let before = out.get(end).map(|&(_, s)| s);
        // A short rest or deposit was shown as the work before it while it
        // was the newest state, so it stays that way once it is history.
        if matches!(state, ClipState::Idle | ClipState::Deposit)
            && let Some(before) = before
            // A stop is already judged on the eased body speed; waiting
            // longer would keep the legs striding under a halted suit.
            && !before.is_gait()
        {
            if short {
                for entry in &mut out[i..end] {
                    entry.1 = before;
                }
            } else {
                // The rest's blend starts when it takes effect.
                out[end - 1].0 = start_tick + REST_GRACE * rate;
            }
        }
    }
    out
}

/// How many graph nodes each clip has. A clip can play at two times at once
/// during a crossfade (the descent of a second kneel over the fading first,
/// the idle loop at the exhausted and the rested rate), and one node plays
/// at one time, so each time gets its own node instead of sharing one.
pub(crate) const SLOTS: usize = 3;

impl Phase {
    /// Whether two layers of one clip sample it at the same time.
    fn same(self, other: Phase) -> bool {
        match (self, other) {
            (Phase::At(a), Phase::At(b)) | (Phase::FromEnd(a), Phase::FromEnd(b)) => {
                (a - b).abs() < 1e-4
            }
            (Phase::Looping { rate: a }, Phase::Looping { rate: b }) => a == b,
            (
                Phase::Gait {
                    stride: a,
                    offset: c,
                },
                Phase::Gait {
                    stride: b,
                    offset: d,
                },
            ) => a == b && c == d,
            _ => false,
        }
    }
}

/// Combine layers of one clip at one time and drop empty layers. Layers of
/// one clip at different times stay apart; each gets its own node.
fn merge(layers: Vec<Layer>) -> Vec<Layer> {
    let mut out: Vec<Layer> = Vec::with_capacity(layers.len());
    for layer in layers.into_iter().filter(|l| l.weight > 1e-4) {
        match out
            .iter_mut()
            .find(|l| l.clip == layer.clip && l.phase.same(layer.phase))
        {
            Some(existing) => existing.weight += layer.weight,
            None => out.push(layer),
        }
    }
    out
}

/// The graph node of each layer: `clip.index() * SLOTS` plus its place
/// among the layers of its clip. Which node a layer lands on does not
/// matter, since every node is sampled afresh each frame. In the rare case
/// of more times than nodes, the lightest extra shares the heaviest node.
pub(crate) fn assign_nodes(layers: &[Layer]) -> Vec<(usize, Layer)> {
    let mut out: Vec<(usize, Layer)> = Vec::with_capacity(layers.len());
    for clip in Clip::ALL {
        let mut mine: Vec<Layer> = layers.iter().filter(|l| l.clip == clip).copied().collect();
        mine.sort_by(|a, b| b.weight.total_cmp(&a.weight));
        for (k, layer) in mine.iter().enumerate() {
            if k < SLOTS {
                out.push((clip.index() * SLOTS + k, *layer));
            } else if let Some(first) = out.iter_mut().find(|(n, _)| *n == clip.index() * SLOTS) {
                first.1.weight += layer.weight;
            }
        }
    }
    out
}

/// The sample time in seconds of a layer in a clip `duration` long.
/// `cycle(stride)` gives the observed gait fraction for a stride scale;
/// `seconds` is replay seconds and `agent` keeps suits out of lockstep.
pub(crate) fn sample_time(
    phase: Phase,
    duration: f32,
    seconds: f32,
    agent: usize,
    cycle: impl Fn(f64) -> f32,
) -> f32 {
    let duration = duration.max(0.01);
    match phase {
        Phase::Gait { stride, offset } => (cycle(stride) + offset).rem_euclid(1.0) * duration,
        Phase::Looping { rate } => (seconds * rate + agent as f32 * 0.17).rem_euclid(duration),
        // Bevy wraps even a zero-speed player at exactly the duration.
        // Keep the end pose through the fade into work or idle.
        Phase::At(t) => t.clamp(0.0, duration.next_down()),
        Phase::FromEnd(t) => (duration - t).clamp(0.0, duration.next_down()),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const RATE: f32 = 60.0;

    /// States newest first from `(tick, state)` frames oldest first, as the
    /// viewer gathers them at `now`.
    fn at(frames: &[(f32, ClipState)], now: f32) -> Vec<Layer> {
        let mut states: Vec<(f32, ClipState)> = Vec::new();
        for &(t, s) in frames.iter().rev().filter(|(t, _)| *t <= now) {
            if states
                .last()
                .is_some_and(|(t, _)| now - t > LOOKBACK * RATE)
            {
                break;
            }
            states.push((t, s));
        }
        if let Some(first) = states.first_mut() {
            first.0 = first.0.min(now);
        }
        blend(&states, now, RATE)
    }

    fn weight(layers: &[Layer], clip: Clip) -> f32 {
        layers
            .iter()
            .filter(|l| l.clip == clip)
            .map(|l| l.weight)
            .sum()
    }

    fn total(layers: &[Layer]) -> f32 {
        layers.iter().map(|l| l.weight).sum()
    }

    #[test]
    fn states_follow_the_observed_motion() {
        use ClipState as S;
        assert_eq!(
            ClipState::from_motion(AgentMotion::Walk, false, 10.0),
            S::Walk
        );
        assert_eq!(
            ClipState::from_motion(AgentMotion::Walk, true, 10.0),
            S::CarryWalk
        );
        assert_eq!(
            ClipState::from_motion(AgentMotion::Walk, true, 30.0),
            S::Run
        );
        assert_eq!(
            ClipState::from_motion(AgentMotion::Gather, false, 0.0),
            S::Kneel
        );
        assert_eq!(
            ClipState::from_motion(AgentMotion::Process, true, 0.0),
            S::StandWork
        );
        assert_eq!(
            ClipState::from_motion(AgentMotion::Repair, true, 0.0),
            S::StandWork
        );
        assert_eq!(
            ClipState::from_motion(AgentMotion::Build, true, 0.0),
            S::Build
        );
        assert_eq!(
            ClipState::from_motion(AgentMotion::Idle, true, 0.0),
            S::Idle
        );
    }

    #[test]
    fn held_end_poses_do_not_wrap_to_the_standing_frame() {
        let length = Clip::KneelDown.seconds();
        let layers = own(
            ClipState::Kneel,
            Clip::KneelDown.lead_seconds() + ENTER_BLEND * 0.25,
        );
        let down = layers.iter().find(|l| l.clip == Clip::KneelDown).unwrap();
        assert!(down.weight > 0.5);
        for phase in [down.phase, Phase::FromEnd(0.0)] {
            let time = sample_time(phase, length, 0.0, 0, |_| unreachable!());
            assert!(time < length && length - time < 1e-5);
        }
    }

    #[test]
    fn a_kneel_descends_works_and_rises() {
        let frames = [
            (0.0, ClipState::Walk),
            (60.0, ClipState::Kneel),
            (300.0, ClipState::Idle),
        ];
        // Just after the gather starts: the walk fades into the descent.
        let early = at(&frames, 63.0);
        assert!(weight(&early, Clip::Walk) > 0.0);
        assert!(weight(&early, Clip::KneelDown) > 0.0);
        // Mid-descent the descent plays alone, at its own clock.
        let mid = at(&frames, 60.0 + 0.25 * RATE);
        assert_eq!(weight(&mid, Clip::KneelDown), 1.0);
        assert_eq!(mid[0].phase, Phase::At(0.25 * KNEEL_SPEED));
        // Then the held work loop.
        let work = at(&frames, 60.0 + 2.0 * RATE);
        assert_eq!(weight(&work, Clip::KneelWork), 1.0);
        // When the gather ends the rise plays before the idle.
        // The rest takes effect after the grace, and the rise starts then.
        let rise = at(&frames, 300.0 + (REST_GRACE + 0.35) * RATE);
        assert_eq!(weight(&rise, Clip::KneelUp), 1.0);
        let Phase::At(t) = rise[0].phase else {
            panic!("the rise plays forward");
        };
        assert!((t - 0.35).abs() < 1e-3);
        let stood = at(&frames, 300.0 + 1.2 * RATE);
        assert_eq!(weight(&stood, Clip::Idle), 1.0);
    }

    /// A kneel cut short in its descent rises from the depth it reached,
    /// fading in from the descent rather than cutting to a full kneel.
    #[test]
    fn a_cut_short_kneel_rises_from_its_depth() {
        let frames = [
            (0.0, ClipState::Walk),
            (60.0, ClipState::Kneel),
            (78.0, ClipState::StandWork),
        ];
        let cut = at(&frames, 78.0 + 0.05 * RATE);
        assert!(weight(&cut, Clip::KneelDown) > 0.0, "{cut:?}");
        let rise = cut.iter().find(|l| l.clip == Clip::KneelUp).unwrap();
        let Phase::At(t) = rise.phase else {
            panic!("the rise plays forward");
        };
        // 0.3 s of the 0.5 s descent leaves the rise two fifths in.
        let start = (1.0 - 0.3 / 0.5) * 0.7;
        assert!((t - (start + 0.05)).abs() < 0.02, "{t}");
    }

    #[test]
    fn a_deposit_sets_the_load_down_then_works() {
        let frames = [(0.0, ClipState::CarryWalk), (100.0, ClipState::Deposit)];
        // After a walk the deposit takes effect at once.
        let lead = at(&frames, 100.0 + 0.3 * RATE);
        let pick = lead.iter().find(|l| l.clip == Clip::PickUp).unwrap();
        let Phase::FromEnd(t) = pick.phase else {
            panic!("the set-down plays backward");
        };
        assert!((t - 0.3).abs() < 1e-3);
        assert_eq!(pick.weight, 1.0);
        let later = at(&frames, 100.0 + 2.0 * RATE);
        assert_eq!(weight(&later, Clip::Interact), 1.0);
    }

    #[test]
    fn a_walk_eases_into_a_run_in_step() {
        let frames = [(0.0, ClipState::Walk), (120.0, ClipState::Run)];
        let mid = at(&frames, 120.0 + 0.15 * RATE);
        assert!((weight(&mid, Clip::Walk) - 0.5).abs() < 1e-4);
        assert!((weight(&mid, Clip::Run) - 0.5).abs() < 1e-4);
        let run = mid.iter().find(|l| l.clip == Clip::Run).unwrap();
        assert_eq!(
            run.phase,
            Phase::Gait {
                stride: RUN_STRIDE,
                offset: RUN_PHASE
            }
        );
        // At zero travel both clips sample the left foot furthest forward.
        let at_start = sample_time(run.phase, 1.0, 0.0, 0, |_| 0.0);
        assert!((at_start - RUN_PHASE).abs() < 1e-6);
    }

    #[test]
    fn short_gaps_between_repeated_work_do_not_stand_down() {
        let frames = [
            (0.0, ClipState::Idle),
            (60.0, ClipState::StandWork),
            (90.0, ClipState::Idle),
            (93.0, ClipState::StandWork),
            (123.0, ClipState::Idle),
        ];
        for now in [91.0, 92.0, 95.0, 110.0, 125.0] {
            assert_eq!(weight(&at(&frames, now), Clip::Interact), 1.0, "{now}");
        }
        // A rest that lasts does take over, from where it began.
        let rested = at(&frames, 123.0 + 0.4 * RATE);
        assert_eq!(weight(&rested, Clip::Idle), 1.0);
    }

    #[test]
    fn a_one_frame_deposit_between_repeats_is_absorbed() {
        let frames = [
            (0.0, ClipState::Idle),
            (60.0, ClipState::StandWork),
            (93.0, ClipState::Deposit),
            (95.0, ClipState::StandWork),
        ];
        for now in [94.0, 96.0, 100.0, 110.0] {
            assert_eq!(weight(&at(&frames, now), Clip::Interact), 1.0, "{now}");
        }
    }

    #[test]
    fn a_repel_strikes_quickly() {
        let frames = [(0.0, ClipState::Idle), (60.0, ClipState::Repel)];
        let struck = at(&frames, 60.0 + 0.1 * RATE);
        assert_eq!(weight(&struck, Clip::Punch), 1.0);
    }

    #[test]
    fn a_long_rest_looks_around() {
        let frames = [(0.0, ClipState::Walk), (10.0, ClipState::Idle)];
        assert_eq!(weight(&at(&frames, 10.0 + 2.0 * RATE), Clip::Idle), 1.0);
        let look = at(&frames, 10.0 + (IDLE_LOOK_AFTER + 1.0) * RATE);
        const { assert!(IDLE_LOOK_AFTER + IDLE_LOOK_BLEND + 0.85 + REST_GRACE < LOOKBACK) };
        assert_eq!(weight(&look, Clip::IdleLook), 1.0);
        // Past the lookback the rest counts as long settled.
        let settled = at(&frames, 10.0 + (LOOKBACK + 3.0) * RATE);
        assert_eq!(weight(&settled, Clip::IdleLook), 1.0);
    }

    #[test]
    fn weights_sum_to_one_and_depend_only_on_the_tick() {
        let states = [
            ClipState::Idle,
            ClipState::Walk,
            ClipState::Run,
            ClipState::CarryWalk,
            ClipState::Kneel,
            ClipState::Deposit,
            ClipState::StandWork,
            ClipState::Build,
            ClipState::Repel,
            ClipState::Wave,
            ClipState::Talk,
            ClipState::Exhausted,
        ];
        let frames: Vec<(f32, ClipState)> = (0..60)
            .map(|i| (i as f32 * 17.0, states[(i * 7) % states.len()]))
            .collect();
        for step in 0..1000 {
            let now = step as f32 * 1.03;
            let layers = at(&frames, now);
            assert!((total(&layers) - 1.0).abs() < 1e-4, "{now}: {layers:?}");
            for (i, a) in layers.iter().enumerate() {
                for b in &layers[i + 1..] {
                    assert!(!(a.clip == b.clip && a.phase.same(b.phase)), "{layers:?}");
                }
            }
            assert_eq!(
                at(&frames, now),
                layers,
                "the same tick gives the same blend"
            );
        }
    }

    /// States as the viewer reads them: the current one at `now`, then a
    /// fixed grid back through the lookback, from a schedule of
    /// `(start tick, state)` oldest first.
    fn on_grid(schedule: &[(f32, ClipState)], now: f32) -> Vec<Layer> {
        let state_at = |t: f32| {
            schedule
                .iter()
                .rev()
                .find(|(start, _)| *start <= t)
                .map(|&(_, s)| s)
        };
        let step = GRID * RATE;
        let mut states = vec![(now, state_at(now).unwrap())];
        let mut t = (now / step).floor() * step;
        if t >= now {
            t -= step;
        }
        while t >= 0.0 && now - t <= LOOKBACK * RATE + step {
            states.push((t, state_at(t).unwrap()));
            t -= step;
        }
        blend(&states, now, RATE)
    }

    /// Every pair of states, and every pair with a short state between,
    /// stepped finely through the change: no clip's weight jumps and no
    /// one-shot clip skips ahead or back, so nothing cuts.
    #[test]
    fn no_transition_cuts() {
        let all = [
            ClipState::Idle,
            ClipState::Exhausted,
            ClipState::Walk,
            ClipState::CarryWalk,
            ClipState::Run,
            ClipState::StandWork,
            ClipState::Kneel,
            ClipState::Build,
            ClipState::Deposit,
            ClipState::Repel,
            ClipState::Wave,
            ClipState::Talk,
        ];
        // The steepest blend is the 0.08 s fade into a repel; a second fade
        // still running underneath can add to it, but a cut is far larger.
        let dt = 0.5;
        let max_weight_step = 2.0 * dt / (0.08 * RATE) + 1e-3;
        let max_phase_step = 2.0 * dt / RATE + 1e-4;
        // Each layer now must continue a layer of the same clip at the same
        // time (a one-shot moved on by at most a step, a loop at the same
        // rate, a gait on the same stride) with its weight moved by at most
        // a step; a layer with no such partner must be faint, so it is
        // fading in or out rather than cutting.
        let continues = |p: &Layer, n: &Layer| {
            p.clip == n.clip
                && match (p.phase, n.phase) {
                    (Phase::At(a), Phase::At(b)) | (Phase::FromEnd(a), Phase::FromEnd(b)) => {
                        (a - b).abs() <= max_phase_step
                    }
                    (x, y) => x.same(y),
                }
        };
        let check = |schedule: &[(f32, ClipState)], from: f32, to: f32| {
            let mut previous = on_grid(schedule, from);
            let mut t = from;
            while t < to {
                t += dt;
                let now = on_grid(schedule, t);
                for (side, other, label) in
                    [(&now, &previous, "appears"), (&previous, &now, "vanishes")]
                {
                    for layer in side.iter() {
                        let partner = other
                            .iter()
                            .filter(|o| continues(o, layer))
                            .map(|o| o.weight)
                            .sum::<f32>();
                        let mine = side
                            .iter()
                            .filter(|o| continues(layer, o))
                            .map(|o| o.weight)
                            .sum::<f32>();
                        assert!(
                            (mine - partner).abs() <= max_weight_step,
                            "{schedule:?} tick {t} {:?} {:?} {label}: weight {mine} against {partner}",
                            layer.clip,
                            layer.phase
                        );
                    }
                }
                previous = now;
            }
        };
        for a in all {
            for b in all {
                // A long second state, past the end of the lookback.
                check(
                    &[(0.0, ClipState::Walk), (60.0, a), (400.0, b)],
                    395.0,
                    720.0,
                );
                for c in all {
                    for gap in [3.0, 8.0, 12.0, 45.0] {
                        let schedule = [
                            (0.0, ClipState::Walk),
                            (60.0, a),
                            (400.0, b),
                            (400.0 + gap, c),
                        ];
                        check(&schedule, 395.0, 470.0 + gap);
                    }
                }
            }
        }
    }

    /// Every clip a suit rests in keeps its feet together under it: the pose
    /// is read from the real rig after the animation systems have run.
    #[test]
    fn a_suit_at_rest_keeps_its_feet_under_it() {
        use bevy::animation::graph::AnimationGraphHandle;
        let mut app = App::new();
        app.add_plugins((
            MinimalPlugins,
            AssetPlugin {
                file_path: concat!(env!("CARGO_MANIFEST_DIR"), "/assets/mesh").into(),
                ..default()
            },
            bevy::world_serialization::WorldSerializationPlugin,
            bevy::transform::TransformPlugin,
            bevy::image::ImagePlugin::default(),
            bevy::mesh::MeshPlugin,
            bevy::gltf::GltfPlugin::default(),
            bevy::camera::visibility::VisibilityPlugin,
            bevy::animation::AnimationPlugin,
        ))
        .init_asset::<StandardMaterial>()
        .init_asset::<bevy::shader::Shader>()
        .add_plugins(bevy::pbr::PbrPlugin::default())
        .add_systems(Update, build_resting_clips);
        app.finish();
        app.cleanup();
        let server = app.world().resource::<AssetServer>().clone();
        let suit = "thaw_scientist_engineer.glb";
        // Each file is loaded once before its parts are asked for: a second
        // load of a file respawns the scenes already made from it.
        let files = [suit, "thaw_scientist_clips.glb"].map(|f| server.load::<bevy::gltf::Gltf>(f));
        for _ in 0..12000 {
            app.update();
            if files.iter().all(|f| server.is_loaded_with_dependencies(f)) {
                break;
            }
            std::thread::sleep(std::time::Duration::from_millis(5));
        }
        let loaded = Clip::ALL.map(|clip| {
            let (index, file) = match clip.source() {
                ClipSource::Suit(i) => (i, suit),
                ClipSource::Library(i) => (i, "thaw_scientist_clips.glb"),
            };
            server.load::<AnimationClip>(format!("{file}#Animation{index}"))
        });
        let (clips, sources) = super::super::iso_world::with_resting_clips(loaded, &server);
        let mut graph = AnimationGraph::new();
        let nodes = clips.clone().map(|c| graph.add_clip(c, 1.0, graph.root));
        let graph = app
            .world_mut()
            .resource_mut::<Assets<AnimationGraph>>()
            .add(graph);
        let scene = server.load(format!("{suit}#Scene0"));
        app.world_mut().spawn((
            super::super::iso_world::RigAnimation::for_test(
                graph.clone(),
                &nodes,
                clips.clone(),
                sources.clone(),
            ),
            WorldAssetRoot(scene.clone()),
        ));
        let find = |app: &mut App| {
            let world = app.world_mut();
            let mut players = world.query_filtered::<Entity, With<AnimationPlayer>>();
            players.iter(world).next()
        };
        let mut settled = 0;
        for _ in 0..4000 {
            app.update();
            let loaded = app.world().resource::<Assets<AnimationClip>>();
            let ready = clips.iter().chain(&sources).all(|c| loaded.contains(c))
                && server.is_loaded_with_dependencies(&scene)
                && find(&mut app).is_some();
            settled = if ready { settled + 1 } else { 0 };
            if settled > 20 {
                break;
            }
            std::thread::sleep(std::time::Duration::from_millis(5));
        }
        let player = find(&mut app).expect("the suit spawned");
        app.world_mut()
            .entity_mut(player)
            .insert(AnimationGraphHandle(graph));
        for clip in [Clip::Idle, Clip::IdleLook, Clip::Talk] {
            for step in 0..12 {
                let mut playing = app.world_mut().get_mut::<AnimationPlayer>(player).unwrap();
                playing.stop_all();
                playing
                    .play(nodes[clip.index()])
                    .set_speed(0.0)
                    .set_seek_time(step as f32 * 0.2);
                app.update();
                app.update();
                let world = app.world_mut();
                let feet: Vec<Vec3> = world
                    .query::<(&Name, &Transform)>()
                    .iter(world)
                    .filter(|(name, _)| ["Foot.L", "Foot.R"].contains(&name.as_str()))
                    .map(|(_, t)| t.translation * 100.0)
                    .collect();
                assert_eq!(feet.len(), 2);
                let apart = feet[0].distance(feet[1]);
                assert!(apart < 0.3, "{clip:?} step {step}: feet {apart} m apart");
            }
        }
    }

    #[test]
    fn graph_order_and_sources_are_distinct() {
        let mut seen = std::collections::HashSet::new();
        for (i, clip) in Clip::ALL.iter().enumerate() {
            assert_eq!(clip.index(), i);
            assert!(seen.insert(format!("{:?}", clip.source())));
        }
    }

    fn animations(path: &str) -> Vec<(String, f32)> {
        let bytes = std::fs::read(format!("{}/assets/mesh/{path}", env!("CARGO_MANIFEST_DIR")))
            .expect("the GLB is in the repository");
        let size = u32::from_le_bytes(bytes[12..16].try_into().unwrap()) as usize;
        let doc: serde_json::Value = serde_json::from_slice(&bytes[20..20 + size]).unwrap();
        doc["animations"]
            .as_array()
            .unwrap()
            .iter()
            .map(|a| {
                let input = a["samplers"][0]["input"].as_u64().unwrap() as usize;
                let end = doc["accessors"][input]["max"][0].as_f64().unwrap() as f32;
                (a["name"].as_str().unwrap().to_string(), end)
            })
            .collect()
    }

    /// The indices above name the right animations in the shipped files,
    /// and the planned one-shot lengths match them.
    #[test]
    fn clip_indices_match_the_files() {
        let suits = [
            "thaw_scientist_surveyor.glb",
            "thaw_scientist_engineer.glb",
            "thaw_scientist_biologist.glb",
            "thaw_scientist_cartographer.glb",
        ]
        .map(animations);
        let library = animations("thaw_scientist_clips.glb");
        for clip in Clip::ALL {
            let found = match clip.source() {
                ClipSource::Suit(i) => {
                    for suit in &suits {
                        assert_eq!(suit[i].0, clip.gltf_name());
                    }
                    &suits[0][i]
                }
                ClipSource::Library(i) => &library[i],
            };
            assert_eq!(found.0, clip.gltf_name(), "{clip:?}");
            if clip.seconds() > 0.0 {
                assert!(
                    (found.1 - clip.seconds()).abs() < 0.01,
                    "{clip:?} {}",
                    found.1
                );
            }
        }
    }
}
